"""Run with python -m unittest -v. Tests use local fixtures or the included audit results."""
import csv
import unittest
from pathlib import Path
from audit_checks import validate_request, run_key, review_price, Outcome, measure, summary
from audit_w19 import bps, spread_result, quantile


def dataset(name):
    with (Path(__file__).parent / "results" / (name+".csv")).open(encoding="utf8",newline="") as fh:
        return list(csv.DictReader(fh))


class Rules(unittest.TestCase):
    def test_bps(self):
        self.assertEqual(bps(.01,20),5)
        self.assertEqual(bps(-.002,20),1)
        self.assertIsNone(bps(.01,0))
        self.assertAlmostEqual(bps(.00001,.001),100)
    def test_invalid(self):
        for val in (float("nan"),float("inf"),-1):
            with self.assertRaises(ValueError):
                bps(.01,val)
    def test_spread(self):
        self.assertEqual(spread_result(10.15,10,9.5,10.5),(False,True))
        for a,b in [(1,1),(2,1),(None,1),(0,1)]:
            self.assertIsNone(spread_result(1,1,a,b))
    def test_grid(self):
        kw=dict(estimate=20.001,reference=20,bound_ok=True,reference_ok=True)
        self.assertEqual(review_price(**kw,grid_change=.003),"REVIEW_REFERENCE")
        self.assertEqual(review_price(**kw,grid_change=.002),"WITHIN_BUDGET")
        self.assertEqual(review_price(**dict(kw,estimate=20.015),grid_change=.001),"OVER_BUDGET")
        self.assertEqual(review_price(**dict(kw,bound_ok=False),grid_change=0),"BOUND_FAIL")
    def test_cache(self):
        base=dict(revision="a",engine="FDM",params={"q":.02,"T":1},grid=[100,100,50],
                  tolerances=[5],seed=42,versions={"ql":"1.44"})
        self.assertEqual(run_key(**base),run_key(**dict(base,params={"T":1,"q":.02})))
        for field,v in dict(grid=[200,200,100],revision="b",tolerances=[1],seed=10).items():
            self.assertNotEqual(run_key(**base),run_key(**dict(base,**{field:v})))
    def test_parameters(self):
        kw=dict(kind="call",s=200,k=200,maturity=1,rho=-.6,steps=252,fixings=12,
                paths=4096,max_work=2_000_000)
        validate_request(**kw)
        for k,bad in dict(kind="x",rho=1.01,paths=1_000_000,steps=253,
                          s=float("nan"),k=0,fixings=False,maturity=-1).items():
            with self.assertRaises(ValueError):
                validate_request(**dict(kw,**{k:bad}))
    def test_times(self):
        def f(i):
            if i==3: raise TimeoutError()
            return Outcome("example","PENDING") if i==2 else Outcome("example","OK",12)
        clock=iter([0,350,400,490,500,505,550,750])
        s=summary(measure(f,range(4),warmup=1,clock=lambda:next(clock)*1_000_000))
        self.assertEqual((s["completed_in_budget"],s["incomplete"],s["total"]),(1,2,3))
        self.assertEqual(s["p95_completed_ms"],90)
        self.assertAlmostEqual(s["p95_all_responses_ms"],189)
    def test_empty_group(self):
        self.assertIsNone(quantile([]))
        with self.assertRaises(ValueError):summary([])


class Snapshot(unittest.TestCase):
    def test_bps_file(self):
        rows={r["comparison"]:r for r in dataset("accuracy")}
        for name,vector in [("W17 BAW selected",[83,170,191,204]),
                            ("W18 hybrid selected",[10,16,16,18]),
                            ("W18 American_Direct Test",[0,3,5,6]),
                            ("W17 Asian research",[0,0,6,9])]:
            self.assertEqual([int(rows[name][f"le_{x}bp"]) for x in (1,5,10,20)],vector)
    def test_heldout(self):
        d=dataset("W18_reference_checks")
        fast=[r for r in d if r["split"]=="test_fast"]
        self.assertEqual((len(d),len(fast)),(216,18))
        self.assertTrue(all(r["kind"]=="call" and float(r["q"])==0 for r in fast))
        self.assertEqual([int(r["case_id"]) for r in fast if float(r["diff_bp"])>5],[73,74])
        self.assertEqual(sum(r["reference_screen_5"]=="True" for r in d),36)
    def test_bands(self):
        r=dataset("W17_price_bands")
        self.assertEqual(sum(int(x["n"]) for x in r),250)
        self.assertEqual(sum(int(x["le_5bp"]) for x in r),170)
    def test_fallback_exclusion(self):
        vals=[r for r in dataset("cases") if r["comparison"]=="W18 hybrid selected"]
        self.assertEqual(len(vals),18)
        self.assertTrue(all(float(r["abs_usd"])>0 for r in vals))


if __name__=="__main__":
    unittest.main()

