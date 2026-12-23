"""Replay published CSV metrics. Python 3.10+, standard library only.
No network, repricing, model loading, or changes to the source dataset.
Usage: python audit_w19.py --data /path/to/02_Data/processed --out /tmp/w19-run
"""
import argparse
import csv
import hashlib
import io
import math
import sys
from pathlib import Path

BUDGETS = (1, 5, 10, 20)
REVISION = "8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def num(v):
    x = float(v)
    require(math.isfinite(x), "non-finite numeric input")
    return x


def flag(value):
    require(value in ("True", "False"), "bad boolean")
    return value == "True"


def bps(delta, ref):
    """No artificial floor. Zero reference => unavailable, tracked separately."""
    d, v = num(delta), num(ref)
    require(v >= 0, "negative option reference")
    return 10000 * abs(d) / v if v > 0 else None


def spread_result(pred, ref, bid, ask):
    """Caller must match instrument, snapshot, units and pricing convention first."""
    if bid is None or ask is None:
        return None
    bid, ask = num(bid), num(ask)
    if not 0 < bid < ask:
        return None
    d = abs(num(pred) - num(ref))
    return (d < 0.10 * (ask - bid), d < 0.20 * (ask - bid))


def quantile(values, p=0.95):
    ordered = sorted(values)
    if not ordered:
        return None
    t = (len(ordered) - 1) * p
    i = int(t)
    return ordered[i] + (ordered[min(i+1, len(ordered)-1)]-ordered[i])*(t-i)


def write_csv(path, rows):
    require(bool(rows), "no results for " + path.name)
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def replay(data):
    sources, totals, detail, times, flags = [], [], [], [], []

    def read(name, n, *keys):
        path = data / (name + ".csv")
        raw = path.read_bytes()
        rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
        require(len(rows) == n and all(None not in r and None not in r.values() for r in rows),
                "unexpected row count or malformed rows in " + name)
        if keys:
            identities = [tuple(r[k] for k in keys) for r in rows]
            require(len(set(identities)) == n, "duplicate key in " + name)
        sources.append(dict(file=path.name, rows=n, sha256=hashlib.sha256(raw).hexdigest()))
        for i, row in enumerate(rows):
            row["_file"], row["_row"] = name, i+2
        return rows

    def score(label, rows, pred, ref, kind="price", difference=False):
        """Rows are selected before scoring. No silent drop of invalid observations."""
        require(len(rows) > 0, "empty selection " + label)
        vals, abs_d = [], []
        for r in rows:
            x, y = num(r[pred]), num(r[ref])
            d = abs(x) if difference else abs(x - y)
            b = bps(d, y)
            if b is not None:
                vals.append(b)
            abs_d.append(d)
            detail.append(dict(comparison=label, kind=kind, file=r["_file"], line=r["_row"],
                case_id=r.get("Case_ID", r.get("case_id", "")), reference_field=ref,
                value_field=pred, reference=y, value=x, abs_usd=d, bps=b))
        totals.append(dict(comparison=label, kind=kind, total=len(rows), valid=len(vals),
            zero_ref=len(rows)-len(vals), mean_abs_usd=sum(abs_d)/len(abs_d),
            p95_bps=quantile(vals), max_bps=max(vals, default=None),
            **{"le_"+str(k)+"bp":sum(v <= k for v in vals) for k in BUDGETS}))

    def timing(label, rows, key, source="cross_case"):
        ms = [1000 * num(x[key]) for x in rows]
        require(len(ms) > 0 and min(ms) >= 0, "invalid timing")
        times.append(dict(name=label, scope=source, n=len(ms), median_ms=quantile(ms,.5),
             p95_ms=quantile(ms), within_100ms=sum(t <= 100 for t in ms)))

    ml = read("W12_ML_Predictions", 400, "case_id")
    full = read("W11_Full_Fourier_Label_Audit", 1000, "case_id")
    cv = read("W12_Fourier_Cross_Validation_Full", 1000, "case_id")
    refs = {r["case_id"]:r for r in full}
    for r in ml:
        w = refs[r["case_id"]]
        require(w["split"] == r["split"] and math.isclose(num(w["fourier_price"]),
                num(r["fourier_reference"]), rel_tol=1e-12), "split/reference mismatch")
    for group, n in (("validation",150), ("test",150), ("stress",100)):
        rows = [r for r in ml if r["split"] == group]
        require(len(rows)==n, "invalid split")
        for name, field in (("BSM","bsm_price"),("MC-HGB","original_ml_price"),
                            ("Fourier-HGB","fourier_trained_price")):
            score("W12 "+name+" "+group, rows, field, "fourier_reference")
        score("W06 MC "+group, [refs[r["case_id"]] for r in rows], "heston_price", "fourier_price")
    score("W12 Lewis vs W11 all", cv, "w12_lewis", "w11_fourier", "cross_method")
    acc = read("W13_Accuracy_Benchmark", 10, "Split", "Method")
    for r in acc:
        if r["Method"] != "Lewis Vectorized":
            continue
        # W13 stored percent values. A maximum below a threshold establishes all passes.
        hi = num(r["Max_RE_pct"])*100
        require(hi>=0, "invalid maximum")
        n = sum(x["split"]==r["Split"] for x in ml)
        require(n>0,"unknown split")
        totals.append(dict(comparison="W13 Lewis vectorized "+r["Split"], kind="maximum_bound",
              total=n, valid=n, zero_ref=0, mean_abs_usd=num(r["MAE"]), p95_bps=None,
              max_bps=hi, **{"le_"+str(k)+"bp": n if hi<=k else None for k in BUDGETS}))
    for r in read("W13_Runtime_Benchmark",26,"Batch_Size","Method"):
        times.append(dict(name="W13 "+r["Method"]+" batch="+r["Batch_Size"],scope="kernel_repeats",
            n=int(r["Repeats"]),median_ms=num(r["Median_ms"]),p95_ms=num(r["P95_ms"]),within_100ms=None))
    crr = read("W14_CRR_Convergence",14,"Option","Steps")
    score("W14 European CRR grid",crr,"CRR_European","BSM_European","grid_check")
    market = read("W14_JPM_Option_Chain_20261202T032634Z",484,"contractSymbol")
    valid = [r for r in market if flag(r["valid_quote"])]
    screened = [r for r in market if flag(r["screen_pass"])]
    tradable = [r for r in screened if 0<num(r["bid"])<num(r["ask"])]
    flags.append(dict(check="JPM snapshot", count=len(market),
        note=f"valid {len(valid)}, screen {len(screened)}, positive spread after screen {len(tradable)}, no joined model prices"))
    asian = read("W15_Asian_Sensitivity",15,"K_over_S","xi")
    for r in asian:
        r["hw95"] = 1.96*num(r["se"])
    score("W15 Asian sampling",asian,"hw95","price","halfwidth",True)
    b16=read("W16_BAW_CRR_Benchmark",168,"Option","K_over_S","Dividend_Yield")
    score("W16 BAW vs CRR",b16,"American_BAW","American_CRR")
    pilot=read("W17_1D_FDM_Pilot",8,"Option","Grid")
    score("W17 1D American FDM vs CRR",pilot,"American_FDM","American_CRR","grid_check")
    score("W17 1D European FDM vs BSM",pilot,"European_FDM","European_BSM","grid_check")
    amc=read("W17_Asian_Adaptive_MC_Benchmark",60,"Case_ID","Method","Mode")
    for mode,method in [("research","Fixed"),("production","Adaptive"),("research","Adaptive")]:
        a=[r for r in amc if r["Mode"]==mode and r["Method"]==method]
        require(len(a)==15, "Asian split")
        for r in a:
            require(math.isclose(1.96*num(r["SE"]),num(r["Halfwidth"]),abs_tol=1e-10),"Asian SE")
        label="W17 Asian "+("fixed" if method=="Fixed" else mode)
        score(label, a,"Halfwidth","Price","halfwidth",True)
        timing(label,a,"Runtime_s")
    b17=read("W17_BAW_Applicability_Grid",2400,"Case_ID")
    ht=read("W17_BAW_Policy_Heldout_Test",480,"Case_ID")
    chosen=[r for r in ht if r["Selected_Route"]=="BAW"]
    for name,block in (("all",b17),("selected",chosen)):
        score("W17 BAW "+name,block,"American_BAW","American_CRR")
        score("W17 exercise premium residual "+name,block,"Premium_Absolute_Error","American_CRR","premium_component",True)
    conv=read("W18_Heston_FDM_Convergence",8,"Option","Time_Grid")
    score("W18 European FDM grid",conv,"European_FDM","European_Analytic","grid_check")
    for kind in ("put","call"):
        rows=[r for r in conv if r["Option"]==kind]
        top=max(rows,key=lambda x:num(x["Time_Grid"]))
        for r in rows:
            r["finest"]=top["American_FDM"]
        score("W18 American "+kind+" grid vs 400",[r for r in rows if r!=top],
              "American_FDM","finest","grid_check")
    lim=read("W18_Heston_FDM_GBM_Validation",18,"Option","xi","q")
    for xi in sorted({r["xi"] for r in lim}):
        a=[r for r in lim if r["xi"]==xi]
        score("W18 FDM vs CRR xi="+xi,a,"American_Heston_FDM","American_CRR","model_limit")
    bounds=read("W18_Heston_FDM_Bounds",18,"Option","K_over_S","q")
    for r in bounds:
        if num(r["American"]) < num(r["Intrinsic"])-1e-6:
            flags.append(dict(check="W18 separate bounds",count=1,
                note=f"{r['Option']} K/S={r['K_over_S']} q={r['q']} deficit={num(r['Intrinsic'])-num(r['American']):.9f}"))
    hybrid=read("W18_Heston_Hybrid_Benchmark",216,"Case_ID")
    held=read("W18_Heston_Policy_Heldout",48,"Case_ID")
    idx={x["Case_ID"]:x for x in hybrid}
    for r in held:
        w=idx[r["Case_ID"]]
        for k in ("Hybrid_Price","American_Heston_FDM","FDM_Grid_Change","K","S","q","T","xi","sigma"):
            require(math.isclose(num(w[k]),num(r[k]),abs_tol=1e-12), "held-out mismatch "+k)
        require(r["Selected_Route"] in {"Hybrid BAW","American Heston FDM"},"unknown route")
    fast=[x for x in held if x["Selected_Route"]=="Hybrid BAW"]
    slow=[x for x in held if x["Selected_Route"]=="American Heston FDM"]
    stable=[x for x in hybrid if flag(x["Reference_Stable"])]
    for name,block in [("all",hybrid),("old-stable",stable),("selected",fast),
                       ("selected with exercise exposure",[r for r in fast if r["Option"]!="call" or num(r["q"])!=0])]:
        if not block:
            flags.append(dict(check="W18 "+name,count=0,note="empty group: N/A"))
            continue
        score("W18 hybrid "+name,block,"Hybrid_Price","American_Heston_FDM")
        score("W18 grid change "+name,block,"FDM_Grid_Change","American_Heston_FDM","grid_change",True)
    for field in ("Hybrid_Price","American_Heston_FDM"):
        below=[]
        for r in hybrid:
            s,k=num(r["S"]),num(r["K"])
            require(r["Option"] in ("call","put"),"unknown option")
            intrinsic=max(0,s-k if r["Option"]=="call" else k-s)
            if num(r[field])<intrinsic-1e-6:
                below.append(r["Case_ID"])
        flags.append(dict(check=field+" below intrinsic",count=len(below),note="IDs "+" ".join(below)))
    for desc,subset in (("full",hybrid),("fallback",slow)):
        failed=[r["Case_ID"] for r in subset if not flag(r["Reference_Stable"])]
        flags.append(dict(check=desc+" unstable",count=len(failed),note="IDs "+" ".join(failed)))
    timing("W18 hybrid calculation",fast,"Hybrid_Runtime_s")
    timing("W18 fallback subset",slow,"Reference_Runtime_s")
    timing("W18 direct baseline",held,"Reference_Runtime_s")
    timing("W18 router estimate",held,"Estimated_Policy_Runtime_s","cross_case_estimate")
    cal=read("W18_Calibration_Pricing_Evaluation",48,"Method","Case_ID")
    for method in ("European_Adjusted","American_Direct"):
        for split,n in (("Calibration",18),("Test",6)):
            sub=[r for r in cal if r["Split"]==split and r["Method"]==method]
            require(len(sub)==n,"calibration split")
            score("W18 "+method+" "+split,sub,"Predicted_American","American_Quote","synthetic_quote")
    fast_ids={r["Case_ID"] for r in fast}
    slow_ids={r["Case_ID"] for r in slow}
    bands=[]
    for lo,hi in [(0,0.01),(0.01,1),(1,10),(10,math.inf)]:
        group=[r for r in chosen if lo<=num(r["American_CRR"])<hi]
        require(len(group)>0,"missing price band")
        error=[abs(num(r["American_BAW"])-num(r["American_CRR"])) for r in group]
        bands.append(dict(usd_min_incl=lo,usd_max_excl=hi,n=len(group),
            median_abs_usd=quantile(error,.5),
            **{"le_"+str(k)+"bp":sum(bps(e,r["American_CRR"])<=k for e,r in zip(error,group)
                if num(r["American_CRR"])>0) for k in BUDGETS}))
    reference=[]
    for r in hybrid:
        v=num(r["American_Heston_FDM"])
        require(v>0, "non-positive FDM quote")
        delta=num(r["FDM_Grid_Change"])
        err=abs(num(r["Hybrid_Price"])-v)
        euro=num(r["European_FDM_Error"])
        require(min(delta,euro)>=0,"negative grid diagnostic")
        state=("test_fast" if r["Case_ID"] in fast_ids else
               "test_fdm" if r["Case_ID"] in slow_ids else "train_or_validation")
        q=dict(case_id=r["Case_ID"],split=state,kind=r["Option"],q=r["q"],ks=r["K_over_S"],
               fdm=v,abs_usd=err,diff_bp=bps(err,v),grid_bp=bps(delta,v),euro_check_bp=bps(euro,v))
        for k in BUDGETS:
            tol=k*v/10000
            stable_now=max(delta,euro)<=tol/4
            q["reference_screen_"+str(k)]=stable_now
            q["buffered_screen_"+str(k)]=stable_now and flag(r["BAW_Valid"]) and err+2*delta<=tol
        reference.append(q)
    return {"accuracy":totals,"cases":detail,"latency":times,"diagnostics":flags,"inputs":sources,
            "W17_price_bands":bands,"W18_reference_checks":reference}



def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", required=True, type=Path,help="02_Data/processed")
    ap.add_argument("--out", type=Path, help="fresh output directory outside the project")
    args=ap.parse_args()
    dat=args.data.resolve(strict=True)
    outputs=replay(dat)
    if args.out:
        out=args.out.resolve()
        root=dat.parent.parent if dat.name=="processed" and dat.parent.name=="02_Data" else dat
        require(not out.is_relative_to(root),"use an output folder outside the input project")
        out.mkdir(parents=True,exist_ok=False)
        for stem,rows in outputs.items():
            write_csv(out/(stem+".csv"),rows)
    else:
        w=csv.DictWriter(sys.stdout,fieldnames=list(outputs["accuracy"][0]))
        w.writeheader()
        w.writerows(outputs["accuracy"])


if __name__=="__main__":
    main()

