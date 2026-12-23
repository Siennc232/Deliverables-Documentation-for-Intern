"""Diagnostic helpers for a future quote adapter. No market calls or pricing code."""
from dataclasses import dataclass
from hashlib import sha256
import json
from time import perf_counter_ns

from audit_w19 import bps, num, quantile, require


def run_key(*, revision, engine, params, grid, tolerances, seed, versions):
    """Fingerprint the complete benchmark specification, separate from Case_ID."""
    record = dict(schema=1, revision=revision, engine=engine, params=params,
                  grid=grid, tolerances=tolerances, seed=seed, versions=versions)
    raw = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return sha256(raw).hexdigest()


def validate_request(*, kind, s, k, maturity, rho, steps, fixings, paths, max_work):
    """Illustrative Asian input guard. max_work must come from a trusted server config."""
    require(kind == "call", "the W15 payoff is a fixed-strike arithmetic Asian call")
    for v in (s, k, maturity, rho):
        require(type(v) in (float, int), "numeric fields required")
        num(v)
    require(min(s,k,maturity)>0 and -1<=rho<=1, "invalid contract")
    require(all(type(n) is int and n>0 for n in (steps,fixings,paths,max_work)), "bad count")
    require(steps%fixings == 0, "unaligned fixing dates")
    require(paths*steps<=max_work, "work limit exceeded")


def review_price(*, estimate, reference, grid_change, bound_ok, reference_ok, limit_bp=5):
    """Offline only. grid_change is a warning indicator, not an error bound."""
    require(num(limit_bp)>0 and num(grid_change)>=0, "bad threshold")
    price, ref = num(estimate), num(reference)
    if price < 0 or bound_ok is not True:
        return "BOUND_FAIL"
    if ref <= 0 or reference_ok is not True:
        return "REVIEW_REFERENCE"
    if bps(grid_change,ref)>limit_bp/4:
        return "REVIEW_REFERENCE"
    return "WITHIN_BUDGET" if bps(price-ref,ref)<=limit_bp else "OVER_BUDGET"


@dataclass(frozen=True)
class Outcome:
    route: str
    status: str   # OK / PENDING / REJECTED / ERROR
    price: float | None = None


def measure(call, requests, *, warmup=0, clock=perf_counter_ns):
    """Time a caller-supplied synchronous, fully completed request boundary.

    Include input preparation/serialization in 'call' if it belongs to the boundary.
    Timeout handling must be configured on the actual transport or worker.
    Keep offline reference computation outside the measured region.
    """
    requests=list(requests)
    require(type(warmup) is int and 0<=warmup<len(requests), "invalid warmup")
    raw=[]
    for i,req in enumerate(requests):
        start=clock()
        try:
            result=call(req)
            require(isinstance(result,Outcome), "missing outcome")
            require(result.status in {"OK","PENDING","REJECTED","ERROR"}, "bad status")
            if result.status=="OK":
                require(num(result.price)>=0, "invalid price")
        except Exception as e:
            result=Outcome("unknown","ERROR")
            reason=type(e).__name__
        else:
            reason=""
        ms=(clock()-start)/1_000_000
        raw.append(dict(index=i, warmup=i<warmup, ms=ms, status=result.status,
                        route=result.route, price=result.price, error_type=reason))
    return raw


def summary(raw, deadline_ms=100):
    require(num(deadline_ms)>0, "invalid latency target")
    data=[r for r in raw if not r["warmup"]]
    require(len(data)>0, "no timed requests")
    finished=[r for r in data if r["status"]=="OK"]
    return dict(total=len(data),completed=len(finished),
                p95_all_responses_ms=quantile([r["ms"] for r in data]),
                p95_completed_ms=quantile([r["ms"] for r in finished]),
                completed_in_budget=sum(r["ms"]<=deadline_ms for r in finished),
                incomplete=len(data)-len(finished))

