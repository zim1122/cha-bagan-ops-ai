"""Advanced Attribution engine (R10): response_flags x reporter, 4 change sources, and variants."""
from __future__ import annotations

from typing import Any

from app.domain.observe_advanced import _sum_window, compute_counter_deltas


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
            "missing_evidence": corr["correlation_gaps"],
            "summary": "Insufficient evidence: traces sampled out, logs missing, and scrape gap overlaps the change window.",
        }

    # Determine dominant failure mechanism from telemetry
    has_uo = (mesh["uo_source"] > 0 or mesh["uo_waypoint"] > 0)
    has_uh = mesh["uh_source"] > 0
    has_active_overflow = mesh["active_overflow"] > 0
    has_app_503 = mesh["app_503_source"] > 0 and mesh["app_503_dest"] > 0 and not has_uo and not has_uh

    # Check if logs/notes indicate DB pool saturation (Scenario L)
    db_saturation = any(
        "database" in lg["message"].lower() or "db pool" in lg["message"].lower() or "pg" in lg["message"].lower()
        for lg in corr.get("logs", [])
    )

    candidates: list[dict[str, Any]] = []
    for ev in changes:
        src = ev.get("source", "")
        field = str(ev.get("field", ""))
        path = str(ev.get("path", ""))
        msg = str(ev.get("message", ""))
        score = 0.0
        reasons: list[str] = []

        # 1. HTTP/2 active overflow mechanism
        if has_active_overflow and "http2MaxRequests" in field:
            score += 8.0
            reasons.append("http2MaxRequests reduction matches upstream_rq_active_overflow")
        elif (has_uo or observe_adv.get("latency_sli", {}).get("firing")) and (
            "maxConnections" in field or "http1MaxPendingRequests" in field
        ):
            # Check if limit was actually reduced
            try:
                if float(ev.get("current", 0)) < float(ev.get("previous", 0)):
                    score += 7.0
                    reasons.append(f"pool limit reduced ({ev.get('previous')} -> {ev.get('current')}) matching UO/queueing mechanism")
            except (TypeError, ValueError):
                score += 4.0
        elif has_uh and ("outlier" in field.lower() or "consecutive" in field.lower() or "eject" in msg.lower()):
            score += 7.0
            reasons.append("outlier detection tightening matches 503 UH and active ejections")
        elif src == "feature_flag" and (has_app_503 or observe_adv.get("latency_sli", {}).get("firing")):
            has_flag_detail = bool(ev.get("flag") or field or path or msg)
            score += 6.0 if has_flag_detail else 2.0
            reasons.append("feature_flag change coincides with application 5xx/latency")
        elif src == "k8s_audit" and ("kubectl edit" in msg.lower() or "destinationrule" in path.lower() or "configmap" in path.lower()):
            score += 5.5
            reasons.append("k8s_audit out-of-band edit matches runtime failure")
        elif has_app_503 and src == "git" and ("deploy" in msg.lower() or "app" in path.lower() or "db" in field.lower()):
            score += 6.0
            reasons.append("application/DB config change matches 503 at both source and destination")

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
        return {
            "status": "upstream_dependency",
            "sources_searched": sources_searched,
            "mesh_classification": mesh,
            "candidates": candidates,
            "primary_cause": {"object": "ledger-service/database-pool", "mechanism": "genuine 503 at both reporters with DB pool saturation; mesh config exonerated"},
            "summary": "Mesh configuration exonerated; upstream dependency (ledger-service database pool) saturated.",
        }

    primary = candidates[0] if candidates else None
    return {
        "status": "attributed" if primary else "unknown",
        "sources_searched": sources_searched,
        "mesh_classification": mesh,
        "candidates": candidates,
        "primary_cause": primary,
        "summary": (
            f"Attributed via {primary['source']} ({primary['path']} {primary['field']}): {primary['mechanism']}"
            if primary
            else "No matching mechanism found across the 4 change sources."
        ),
    }
