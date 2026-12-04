"""Cross-signal Correlation engine (R9): trace_id / x-request-id joins, orphan spans, and query links."""
from __future__ import annotations

from typing import Any


def normalize_span_attributes(attrs: list[dict[str, Any]] | dict[str, Any]) -> dict[str, Any]:
    """Anti-corruption layer: normalize OTLP KeyValue list or dict and unify http.status_code."""
    out: dict[str, Any] = {}
    if isinstance(attrs, dict):
        out = dict(attrs)
    elif isinstance(attrs, list):
        for item in attrs:
            key = item.get("key")
            val_obj = item.get("value", {})
            if not key or not isinstance(val_obj, dict):
                continue
            for vkey in ("stringValue", "intValue", "doubleValue", "boolValue"):
                if vkey in val_obj:
                    val = val_obj[vkey]
                    if vkey == "intValue":
                        val = int(val)
                    out[key] = val
                    break

    # Semconv normalization: copy http.status_code -> http.response.status_code
    if "http.status_code" in out and "http.response.status_code" not in out:
        out["http.response.status_code"] = out["http.status_code"]
    if "http.response.status_code" in out and "http.status_code" not in out:
        out["http.status_code"] = out["http.response.status_code"]
    return out


def correlate_signals(raw: dict[str, Any], observe_adv: dict[str, Any]) -> dict[str, Any]:
    """Join OTLP traces, OTLP logs, and Prometheus counters; report gaps and query links."""
    otlp = raw.get("otlp", {})
    resource_spans = otlp.get("traces", {}).get("resourceSpans", [])
    resource_logs = otlp.get("logs", {}).get("resourceLogs", [])

    spans: list[dict[str, Any]] = []
    span_ids: set[str] = set()
    for rs in resource_spans:
        res_attrs = normalize_span_attributes(rs.get("resource", {}).get("attributes", []))
        svc = res_attrs.get("service.name", "unknown")
        for ss in rs.get("scopeSpans", []):
            for sp in ss.get("spans", []):
                attrs = normalize_span_attributes(sp.get("attributes", []))
                sid = sp.get("spanId", "")
                span_ids.add(sid)
                spans.append(
                    {
                        "trace_id": sp.get("traceId", ""),
                        "span_id": sid,
                        "parent_span_id": sp.get("parentSpanId"),
                        "service": svc,
                        "name": sp.get("name", ""),
                        "kind": sp.get("kind"),
                        "status": sp.get("status", {}),
                        "attributes": attrs,
                    }
                )

    logs: list[dict[str, Any]] = []
    for rl in resource_logs:
        res_attrs = normalize_span_attributes(rl.get("resource", {}).get("attributes", []))
        svc = res_attrs.get("service.name", "unknown")
        for sl in rl.get("scopeLogs", []):
            for lr in sl.get("logRecords", []):
                attrs = normalize_span_attributes(lr.get("attributes", []))
                body = lr.get("body", {})
                msg = body.get("stringValue", str(body)) if isinstance(body, dict) else str(body)
                logs.append(
                    {
                        "trace_id": lr.get("traceId") or attrs.get("trace_id", ""),
                        "request_id": attrs.get("x-request-id") or attrs.get("request_id", ""),
                        "service": svc,
                        "severity": lr.get("severityText", "INFO"),
                        "message": msg,
                        "attributes": attrs,
                    }
                )

    # Detect orphan CLIENT spans (kind == 3 or "SPAN_KIND_CLIENT") whose parentSpanId is missing or absent
    orphan_client_spans: list[dict[str, Any]] = []
    for sp in spans:
        is_client = sp["kind"] in (3, "SPAN_KIND_CLIENT", "CLIENT")
        parent = sp["parent_span_id"]
        if is_client and (not parent or parent not in span_ids):
            orphan_client_spans.append(sp)

    # Join by trace_id
    traces_by_id: dict[str, dict[str, Any]] = {}
    for sp in spans:
        tid = sp["trace_id"]
        entry = traces_by_id.setdefault(tid, {"trace_id": tid, "spans": [], "logs": []})
        entry["spans"].append(sp)
    for lg in logs:
        tid = lg["trace_id"]
        entry = traces_by_id.setdefault(tid, {"trace_id": tid, "spans": [], "logs": []})
        entry["logs"].append(lg)

    gaps: list[str] = []
    if not spans:
        gaps.append("traces_missing: no OTLP spans available (sampled out or dropped)")
    if not logs:
        gaps.append("logs_missing: no OTLP log records available")
    if observe_adv.get("no_data_alert"):
        gaps.append(f"scrape_gap: missing counter points at indices {observe_adv.get('scrape_gaps', [])}")
    if orphan_client_spans:
        gaps.append(f"broken_propagation: {len(orphan_client_spans)} orphan CLIENT span(s) retained as evidence")

    query_links = {
        "promql": 'sum(increase(istio_requests_total{response_code=~"5.."}[30m])) by (reporter, response_flags, destination_service)',
        "logql": '{service=~"payments-api|ledger-service"} |= "503"',
        "traceql": "{status=error}",
    }

    return {
        "span_count": len(spans),
        "log_count": len(logs),
        "joined_trace_count": len(traces_by_id),
        "orphan_client_spans": orphan_client_spans,
        "spans": spans,
        "logs": logs,
        "correlation_gaps": gaps,
        "query_links": query_links,
    }

