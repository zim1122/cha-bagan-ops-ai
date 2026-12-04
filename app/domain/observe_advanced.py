"""Advanced 72-hour Observe engine (R8): resets, scrape gaps, 4-tier burn rate, merchant & latency SLIs."""
from __future__ import annotations

from typing import Any

from app.domain.config import SLOConfig
from app.domain.models import BurnTierEvaluation


def _parse_window_minutes(win: str) -> int:
    if win.endswith("m"):
        return int(win[:-1])
    if win.endswith("h"):
        return int(win[:-1]) * 60
    if win.endswith("d"):
        return int(win[:-1]) * 24 * 60
    return 5


def compute_counter_deltas(values: list[float | None]) -> tuple[list[float | None], int, list[int]]:
    """Compute per-minute increments for a cumulative counter, handling resets and null scrape gaps."""
    deltas: list[float | None] = [0.0 if values and values[0] is not None else None]
    resets = 0
    gap_indices: list[int] = []

    if values and values[0] is None:
        gap_indices.append(0)

    for i in range(1, len(values)):
        curr = values[i]
        prev = values[i - 1]
        if curr is None:
            gap_indices.append(i)
            deltas.append(None)
            continue
        if prev is None:
            deltas.append(None)
            continue
        if curr < prev:
            resets += 1
            deltas.append(float(curr))
        else:
            deltas.append(float(curr - prev))

    return deltas, resets, gap_indices


def _sum_window(deltas: list[float | None], minutes: int) -> float:
    tail = deltas[-minutes:] if minutes < len(deltas) else deltas
    return sum(v for v in tail if v is not None)


def _estimate_p99_ms(bucket_deltas_by_le: dict[str, list[float | None]], window_minutes: int = 15) -> float | None:
    """Estimate p99 latency (ms) from cumulative histogram bucket deltas over the trailing window."""
    if not bucket_deltas_by_le:
        return None
    counts: dict[str, float] = {
        le: _sum_window(deltas, window_minutes)
        for le, deltas in bucket_deltas_by_le.items()
    }
    total = counts.get("+Inf", 0.0)
    if total <= 0:
        return None
    target = 0.99 * total
    numeric_les = sorted((float(k), k) for k in counts if k != "+Inf")
    prev_le = 0.0
    prev_cnt = 0.0
    for le_val, le_key in numeric_les:
        cnt = counts[le_key]
        if cnt >= target:
            span_cnt = max(cnt - prev_cnt, 1e-9)
            frac = (target - prev_cnt) / span_cnt
            return round(prev_le + frac * (le_val - prev_le), 1)
        prev_le = le_val
        prev_cnt = cnt
    return 1000.0


def evaluate_advanced_observe(
    raw: dict[str, Any],
    slo_config: SLOConfig,
    service: str = "payments-api",
    objective_override: float | None = None,
    budgeting_method_override: str | None = None,
) -> dict[str, Any]:
    """Evaluate 72h 1-minute counters for R8: tiers, resets, gaps, merchant SLI, low-traffic, and latency SLI."""
    svc_cfg = slo_config.services.get(service)
    objective = objective_override if objective_override is not None else (svc_cfg.objective if svc_cfg else 0.999)
    budgeting_method = budgeting_method_override or (svc_cfg.budgeting_method if svc_cfg else "occurrences")
    error_budget_rate = max(1.0 - objective, 1e-9)

    counters: list[dict[str, Any]] = raw.get("counters", [])
    total_points = int(raw.get("window", {}).get("points", 4320))

    total_resets = 0
    all_gap_indices: set[int] = set()

    # Aggregate request deltas per minute
    req_total_per_min = [0.0] * total_points
    req_error_per_min = [0.0] * total_points
    merchant_deltas: dict[str, dict[str, list[float | None]]] = {}
    route_stats: dict[str, dict[str, float]] = {}
    bucket_deltas: dict[str, list[float | None]] = {}

    for series in counters:
        name = series.get("name", "")
        labels = series.get("labels", {})
        values = series.get("values", [])
        if series.get("type") == "gauge":
            continue

        deltas, resets, gaps = compute_counter_deltas(values)
        total_resets += resets
        all_gap_indices.update(gaps)

        if name == "istio_requests_total":
            # Edge / payments-api or destination series
            code = str(labels.get("response_code", "200"))
            is_err = code.startswith("5")
            reporter = labels.get("reporter", "")
            dest = labels.get("destination_service", "")
            route = labels.get("route")

            # Count user-visible edge traffic (payments-api destination or source->ledger if no payments-api error)
            if dest == service or (reporter == "destination" and dest == service):
                for i, d in enumerate(deltas):
                    if d is not None:
                        req_total_per_min[i] += d
                        if is_err:
                            req_error_per_min[i] += d

            if route:
                rs = route_stats.setdefault(route, {"total": 0.0, "errors": 0.0})
                s_val = sum(d for d in deltas[-60:] if d is not None)
                rs["total"] += s_val
                if is_err:
                    rs["errors"] += s_val

        elif name == "payments_requests_total":
            merchant = str(labels.get("merchant", "unknown"))
            outcome = str(labels.get("outcome", "success"))
            m_entry = merchant_deltas.setdefault(merchant, {})
            m_entry[outcome] = deltas

        elif name == "istio_request_duration_milliseconds_bucket":
            le = str(labels.get("le", "+Inf"))
            if le not in bucket_deltas:
                bucket_deltas[le] = list(deltas)
            else:
                for i, d in enumerate(deltas):
                    if d is not None and bucket_deltas[le][i] is not None:
                        bucket_deltas[le][i] = (bucket_deltas[le][i] or 0.0) + d

    # Fallback if destination_service == service had no error series (e.g. ledger-service downstream errors)
    # Also compute dual-window burn-rate tiers
    def _window_error_rate(minutes: int) -> float:
        tot = sum(req_total_per_min[-minutes:])
        err = sum(req_error_per_min[-minutes:])
        if budgeting_method == "timeslices":
            t_slice = req_total_per_min[-minutes:]
            e_slice = req_error_per_min[-minutes:]
            bad_slices = sum(
                1 for t, e in zip(t_slice, e_slice)
                if t > 0 and (e / t) > error_budget_rate
            )
            return (bad_slices / max(len(t_slice), 1)) * error_budget_rate
        return err / tot if tot > 0 else 0.0

    burn_tiers: list[BurnTierEvaluation] = []
    should_page = False
    for tier_cfg in slo_config.burn_rate_ladder:
        l_min = _parse_window_minutes(tier_cfg.long)
        s_min = _parse_window_minutes(tier_cfg.short)
        l_burn = _window_error_rate(l_min) / error_budget_rate
        s_burn = _window_error_rate(s_min) / error_budget_rate
        is_burning = (l_burn >= tier_cfg.factor) and (s_burn >= tier_cfg.factor)
        if is_burning and tier_cfg.action == "page":
            should_page = True
        burn_tiers.append(
            BurnTierEvaluation(
                tier=tier_cfg.tier,
                long_window=tier_cfg.long,
                short_window=tier_cfg.short,
                threshold_factor=tier_cfg.factor,
                long_burn_rate=round(l_burn, 3),
                short_burn_rate=round(s_burn, 3),
                is_burning=is_burning,
                action=tier_cfg.action,
            )
        )

    # Per-merchant SLI (trailing 120 minutes)
    failing_merchants: list[dict[str, Any]] = []
    for merchant, outcomes in merchant_deltas.items():
        err_120 = _sum_window(outcomes.get("error", []), 120)
        ok_120 = _sum_window(outcomes.get("success", []), 120)
        tot_120 = err_120 + ok_120
        if tot_120 > 0 and (err_120 / tot_120) >= 0.5:
            failing_merchants.append(
                {
                    "merchant": merchant,
                    "error_rate_2h": round(err_120 / tot_120, 4),
                    "errors_2h": int(err_120),
                    "total_2h": int(tot_120),
                }
            )

    # Low-traffic route guard
    low_traffic_guarded: list[dict[str, Any]] = []
    for route, st in route_stats.items():
        if 0 < st["total"] < 20 and st["errors"] > 0:
            low_traffic_guarded.append(
                {
                    "route": route,
                    "total_1h": int(st["total"]),
                    "errors_1h": int(st["errors"]),
                    "guarded": True,
                    "reason": "low_traffic_guard (< 20 req/h)",
                }
            )

    # Latency SLI (p99 over trailing 30m and 15m)
    p99_30m = _estimate_p99_ms(bucket_deltas, 30)
    p99_15m = _estimate_p99_ms(bucket_deltas, 15)
    latency_sli_firing = (p99_15m is not None and p99_15m > 300.0)

    return {
        "scenario": raw.get("scenario"),
        "service": service,
        "objective": objective,
        "budgeting_method": budgeting_method,
        "points": total_points,
        "counter_resets_detected": total_resets,
        "scrape_gaps": sorted(all_gap_indices),
        "no_data_alert": len(all_gap_indices) > 0,
        "burn_tiers": [t.model_dump() for t in burn_tiers],
        "availability_sli_firing": should_page,
        "latency_sli": {
            "p99_15m_ms": p99_15m,
            "p99_30m_ms": p99_30m,
            "threshold_ms": 300.0,
            "firing": latency_sli_firing,
        },
        "failing_merchants": failing_merchants,
        "low_traffic_guarded_routes": low_traffic_guarded,
    }

