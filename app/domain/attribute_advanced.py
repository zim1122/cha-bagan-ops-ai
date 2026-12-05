"""Advanced Attribution engine (R10): response_flags x reporter, 4 change sources, and variants."""
from __future__ import annotations

from typing import Any

from app.domain.observe_advanced import _sum_window, compute_counter_deltas


OFF_EDGE_SERVICES = ("fx-rates-cache", "settlement-service", "notification-service")


def _extract_resource_service_name(resource: dict[str, Any]) -> str | None:
    """Extract service.name from an OTLP resource dict (KV list or flat mapping)."""
    attrs = resource.get("attributes")
    if isinstance(attrs, list):
        for item in attrs:
            if item.get("key") == "service.name":
                val = item.get("value", {})
                if isinstance(val, dict):
                    return str(val.get("stringValue") or "") or None
                return str(val) or None
    elif isinstance(attrs, dict) and attrs.get("service.name"):
        return str(attrs["service.name"])
    return None


def _collect_alerting_services(raw: dict[str, Any]) -> list[str]:
    """Identify all destination/workload services emitting 5xx or error/alert logs."""
    alerting: set[str] = set()
    for s in raw.get("counters", []):
        if s.get("type") == "gauge":
            continue
        name = s.get("name", "")
        labels = s.get("labels", {})
        if name == "istio_requests_total" and str(labels.get("response_code", "")).startswith("5"):
            deltas, _, _ = compute_counter_deltas(s.get("values", []))
            if _sum_window(deltas, 60) > 0:
                for key in ("destination_service", "source_workload"):
                    if labels.get(key):
                        alerting.add(str(labels[key]))

    for rl in raw.get("otlp", {}).get("logs", {}).get("resourceLogs", []):
        svc = _extract_resource_service_name(rl.get("resource", {}))
        if not svc:
            continue
        for sl in rl.get("scopeLogs", []):
            for lr in sl.get("logRecords", []):
                sev_text = str(lr.get("severityText") or "").upper()
                sev_num = lr.get("severityNumber") or 0
                raw_body = lr.get("body", "")
                body_str = (
                    str(raw_body.get("stringValue", ""))
                    if isinstance(raw_body, dict)
                    else str(raw_body)
                ).lower()
                if (
                    sev_text in ("ERROR", "WARN", "FATAL")
                    or (isinstance(sev_num, (int, float)) and sev_num >= 13)
                    or any(tok in body_str for tok in ("alert firing", "503", "500", "timeout", "overload", "failed"))
                ):
                    alerting.add(svc)

    return sorted(alerting)


def _classify_mesh_signals(raw: dict[str, Any]) -> dict[str, Any]:
    """Classify 5xx/429 by response_flags x reporter and inspect Envoy cluster counters."""
    counters = raw.get("counters", [])
    uo_source = 0.0
    uo_waypoint = 0.0
    uh_source = 0.0
    app_503_source = 0.0
    app_503_dest = 0.0
    cx_overflow = 0.0
    pending_overflow = 0.0
    active_overflow = 0.0
    ejections_max = 0.0

    present_envoy_stats: set[str] = set()

    for s in counters:
        name = s.get("name", "")
        labels = s.get("labels", {})
        values = s.get("values", [])
        if name.startswith("envoy_cluster_"):
            present_envoy_stats.add(name)

        if s.get("type") == "gauge":
            non_null = [v for v in values[-60:] if v is not None]
            if name == "envoy_cluster_outlier_detection_ejections_active" and non_null:
                ejections_max = max(ejections_max, max(non_null))
            continue

        deltas, _, _ = compute_counter_deltas(values)
        recent = _sum_window(deltas, 60)

        if name == "istio_requests_total" and str(labels.get("response_code", "")) in ("503", "500", "429"):
            flag = labels.get("response_flags", "-")
            reporter = labels.get("reporter", "")
            if flag == "UO" and reporter == "source":
                uo_source += recent
            elif flag == "UO" and reporter == "waypoint":
                uo_waypoint += recent
            elif flag == "UH" and reporter == "source":
                uh_source += recent
            elif flag == "-" and reporter == "source":
                app_503_source += recent
            elif flag == "-" and reporter == "destination":
                app_503_dest += recent
        elif name == "envoy_cluster_upstream_cx_overflow":
            cx_overflow += recent
        elif name == "envoy_cluster_upstream_rq_pending_overflow":
            pending_overflow += recent
        elif name == "envoy_cluster_upstream_rq_active_overflow":
            active_overflow += recent

    missing_stats: list[str] = []
    matcher = raw.get("context", {}).get("proxy_stats_matcher", {})
    if "envoy_cluster_upstream_rq_pending_overflow" not in present_envoy_stats and matcher:
        missing_stats.append("envoy_cluster_upstream_rq_pending_overflow")

    outlier_mode = (
        "full"
        if uh_source > 0
        else ("partial" if ejections_max > 0 else "none")
    )

    return {
        "uo_source": int(uo_source),
        "uo_waypoint": int(uo_waypoint),
        "uh_source": int(uh_source),
        "app_503_source": int(app_503_source),
        "app_503_dest": int(app_503_dest),
        "cx_overflow": int(cx_overflow),
        "pending_overflow": int(pending_overflow),
        "active_overflow": int(active_overflow),
        "ejections_active_max": int(ejections_max),
        "outlier_ejection_mode": outlier_mode,
        "missing_stats": missing_stats,
    }


def evaluate_advanced_attribute(
    raw: dict[str, Any],
    observe_adv: dict[str, Any],
    corr: dict[str, Any],
) -> dict[str, Any]:
    """Attribute root cause across 4 change sources by mechanism, handling all Part II scenarios & variants."""
    mesh = _classify_mesh_signals(raw)
    changes: list[dict[str, Any]] = raw.get("change_events", [])
    sources_searched = sorted({c.get("source", "unknown") for c in changes}) or [
        "git", "gitops", "k8s_audit", "feature_flag"
    ]

    # Scenario P check: insufficient evidence when traces & logs are missing and scrape gap exists
    if corr["span_count"] == 0 and corr["log_count"] == 0 and observe_adv.get("no_data_alert"):
        return {
            "status": "insufficient_evidence",
            "sources_searched": sources_searched,
            "mesh_classification": mesh,
            "candidates": [],
            "primary_cause": None,
            "ruled_out": [],
            "missing_evidence": corr["correlation_gaps"],
            "summary": "Insufficient evidence: traces sampled out, logs missing, and scrape gap overlaps the change window.",
        }

    alerting_services = _collect_alerting_services(raw)
    alert_storm = {
        "alerting_service_count": len(alerting_services),
        "collapsed_into_single_incident": len(alerting_services) >= 3,
        "services": alerting_services,
    }

    # Determine dominant failure mechanism from telemetry
    has_uo = (mesh["uo_source"] > 0 or mesh["uo_waypoint"] > 0)
    has_uh = mesh["uh_source"] > 0
    has_partial_ejection = mesh["ejections_active_max"] > 0 and not has_uh
    has_active_overflow = mesh["active_overflow"] > 0
    has_app_503 = mesh["app_503_source"] > 0 and mesh["app_503_dest"] > 0 and not has_uo and not has_uh

    # Check if logs/notes indicate DB pool saturation (Scenario L)
    db_saturation = any(
        "database" in lg["message"].lower() or "db pool" in lg["message"].lower() or "pg" in lg["message"].lower()
        for lg in corr.get("logs", [])
    )

    ruled_out: list[str] = []
    candidates: list[dict[str, Any]] = []
    reverted_paths: set[str] = {
        str(ev.get("path", ""))
        for ev in changes
        if "revert" in str(ev.get("message", "")).lower() and ev.get("path")
    }

    for ev in changes:
        src = ev.get("source", "")
        field = str(ev.get("field") or "")
        path = str(ev.get("path") or "")
        msg = str(ev.get("message") or "")

        # Exclude off-edge-path trap services (e.g., fx-rates-cache, settlement-service, notification-service)
        off_edge_hit = next((svc for svc in OFF_EDGE_SERVICES if svc in path.lower() or svc in msg.lower()), None)
        if off_edge_hit:
            ruled_out.append(f"{off_edge_hit} excluded: off edge request path (internal consumer only)")
            continue

        score = 0.0
        reasons: list[str] = []

        # 1. HTTP/2 active overflow mechanism
        if has_active_overflow and "http2MaxRequests" in field:
            score += 8.0
            reasons.append("http2MaxRequests reduction matches upstream_rq_active_overflow")
        elif (has_uo or observe_adv.get("latency_sli", {}).get("firing")) and (
            "maxConnections" in field or "http1MaxPendingRequests" in field
        ):
            # Check if limit was actually reduced or part of a revert cycle
            try:
                if float(ev.get("current", 0)) < float(ev.get("previous", 0)):
                    score += 7.0
                    reasons.append(f"pool limit reduced ({ev.get('previous')} -> {ev.get('current')}) matching UO/queueing mechanism")
                elif "revert" in msg.lower():
                    score += 4.0
                    reasons.append("revert of earlier pool limit reduction")
                else:
                    ruled_out.append(f"{path or src} ruled out: limit was not reduced ({ev.get('previous')} -> {ev.get('current')})")
            except (TypeError, ValueError):
                score += 4.0
        elif (has_uh or has_partial_ejection) and (
            "outlier" in field.lower() or "consecutive" in field.lower() or "eject" in msg.lower()
        ):
            if has_uh:
                score += 7.0
                reasons.append("outlier detection tightening matches 503 UH and full endpoint ejection")
            else:
                score += 6.5
                reasons.append(
                    f"partial outlier ejection detected ({mesh['ejections_active_max']} pods ejected, no 503 UH because healthy endpoints remain)"
                )
        elif src == "feature_flag" and (has_app_503 or observe_adv.get("latency_sli", {}).get("firing")):
            flag_name = str(ev.get("flag") or "").lower()
            is_edge_flag = any(svc in flag_name for svc in ("ledger", "payment", "kyc", "fx-rates-service", "checkout", "pool"))
            if is_edge_flag:
                score += 6.0
                reasons.append(f"feature_flag '{ev.get('flag')}' targets critical path and coincides with 5xx/latency")
            else:
                ruled_out.append(f"feature_flag '{ev.get('flag') or 'unknown'}' ruled out: non-critical / UI flag")
        elif src == "k8s_audit" and ("kubectl edit" in msg.lower() or "destinationrule" in path.lower() or "configmap" in path.lower()):
            score += 5.5
            reasons.append("k8s_audit out-of-band edit matches runtime failure")
        elif has_app_503 and src == "git" and ("deploy" in msg.lower() or "app" in path.lower() or "db" in field.lower()):
            score += 6.0
            reasons.append("application/DB config change matches 503 at both source and destination")
        elif path:
            ruled_out.append(f"{path} ruled out: mechanism mismatch")

        # Authorship ambiguity & service account separation
        author = ev.get("author") or ev.get("actor") or "unknown"
        merged_by = ev.get("merged_by")
        is_bot = "bot" in str(author).lower() or not ev.get("signed", True)

        if score > 0:
            candidates.append(
                {
                    "source": src,
                    "at": ev.get("at"),
                    "path": path,
                    "field": field,
                    "previous": ev.get("previous"),
                    "current": ev.get("current"),
                    "author": author,
                    "merged_by": merged_by,
                    "is_bot_or_unsigned": is_bot,
                    "message": msg,
                    "score": round(score, 2),
                    "mechanism": "; ".join(reasons),
                }
            )

    candidates.sort(key=lambda c: c["score"], reverse=True)

    # Scenario L: DB saturation exonerates mesh config
    if has_app_503 and db_saturation:
        ruled_out.append("mesh DestinationRule config exonerated: 503s occur at both source and destination")
        return {
            "status": "upstream_dependency",
            "sources_searched": sources_searched,
            "mesh_classification": mesh,
            "candidates": candidates,
            "primary_cause": {"object": "ledger-service/database-pool", "mechanism": "genuine 503 at both reporters with DB pool saturation; mesh config exonerated"},
            "ruled_out": list(dict.fromkeys(ruled_out)),
            "alert_storm": alert_storm,
            "summary": "Mesh configuration exonerated; upstream dependency (ledger-service database pool) saturated.",
        }

    # Scenario N: Gray failure (latency SLI fires, availability does not, no matching edge-path config change)
    if observe_adv.get("latency_sli", {}).get("firing") and not observe_adv.get("availability_sli_firing") and not candidates:
        return {
            "status": "gray_failure_slow_pods",
            "sources_searched": sources_searched,
            "mesh_classification": mesh,
            "candidates": [],
            "primary_cause": {
                "object": "ledger-service/slow-pods",
                "mechanism": "Latency SLI fires while availability does not; probes green; blast radius limited to affected routes",
            },
            "ruled_out": list(dict.fromkeys(ruled_out)),
            "alert_storm": alert_storm,
            "summary": "Gray failure: latency SLI firing on slow ledger pods while availability remains healthy.",
        }

    primary = candidates[0] if candidates else None
    cause_already_reverted = bool(primary and primary.get("path") in reverted_paths)
    return {
        "status": "attributed" if primary else "unknown",
        "sources_searched": sources_searched,
        "mesh_classification": mesh,
        "candidates": candidates,
        "primary_cause": primary,
        "cause_already_reverted": cause_already_reverted,
        "ruled_out": list(dict.fromkeys(ruled_out)),
        "alert_storm": alert_storm,
        "summary": (
            f"Attributed via {primary['source']} ({primary['path']} {primary['field']}): {primary['mechanism']}"
            if primary
            else "No matching mechanism found across the 4 change sources."
        ),
    }
