# W18 — Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning  
**Underlying:** JPM historical spot reference; synthetic American and European vanilla options under Heston  
**Report date:** December 10, 2026  
**Scope:** American Heston finite differences, hybrid pricing-route validation and synthetic calibration comparison

## 1. Executive Summary

- **American Heston FDM:** Integrated QuantLib 1.44's two-dimensional finite-difference engine. At the finest tested baseline grid (400 time × 400 stock × 200 variance), European call and put errors against analytical Heston prices were **0.000268 and 0.000166 USD/share**. The American put changed by 0.004699 USD/share between the last two grids. One of 18 intrinsic-value checks failed by approximately 0.000103 USD/share.
- **Hybrid pricing:** Completed **216** stochastic-volatility scenarios; 210 reference prices met the empirical stability screen, and 114 scenarios (52.78%) passed the conservative hybrid acceptance screen. The W17 CRR-based threshold and tree produced 6/86 and 8/90 false-safe selections respectively when transferred to Heston.
- **Heston-specific routing:** Selected a premium-to-tolerance threshold of **0.165264**. On 48 held-out scenarios, the fast route selected 18 (37.5%), with zero observed false-safe or unresolved fast-route selections. Estimated runtime decreased by **35.40%**; policy MAE versus the numerical FDM reference was 0.001018 USD/share. Four fallback references remain numerically unresolved.
- **Synthetic calibration:** Compared BAW-adjusted European calibration and direct American FDM calibration using 24 synthetic quotes. Direct calibration recovered all five known parameters more closely and reduced held-out American-price RMSE from **0.028709 to 0.010457 USD/share (63.58%)**, while optimizer runtime increased from 0.820 to 83.853 seconds.

## 2. American Heston FDM — Numerical Validation

### Experimental design

Under the risk-neutral Heston model, stock price evolves with drift r − q and stochastic variance v; variance mean-reverts toward θ at rate κ, with vol-of-vol ξ and stock/variance shock correlation ρ. American vanilla options may be exercised before expiry. The finite-difference engine discretizes time, stock and variance and enforces early exercise through its built-in exercise treatment.

| Input | Baseline value |
|:---|---:|
| Spot S₀ and strike K | 239.7100067 USD/share |
| Maturity T | 1 year |
| Risk-free rate r | 4.16% |
| Continuous dividend yield q | 1.918985% |
| Initial and long-run variance v₀, θ | 0.1866672202² |
| Mean reversion κ | 2.0 |
| Vol-of-vol ξ | 0.35 |
| Correlation ρ | −0.60 |

**Implementation:** QuantLib `FdHestonVanillaEngine`, Hundsdorfer scheme, two damping steps. European reference: `AnalyticHestonEngine`. American reference accuracy is assessed through grid changes and pricing constraints; no exact American Heston closed-form reference is assumed. This is integration and validation of an existing numerical engine, not an independently written PDE solver. All monetary prices/errors below are USD/share unless otherwise stated.

### Grid convergence and cost

| Grid (time × stock × variance) | European call error | European put error | American put price | Put exercise premium | American put runtime (s) |
|:---|---:|---:|---:|---:|---:|
| 50 × 50 × 25 | 0.031209 | 0.002207 | 14.709787 | 0.556117 | 0.008307 |
| 100 × 100 × 50 | 0.006753 | 0.000317 | 14.745130 | 0.593984 | 0.075196 |
| 200 × 200 × 100 | 0.001448 | 0.000298 | 14.757835 | 0.606670 | 0.657331 |
| 400 × 400 × 200 | **0.000268** | **0.000166** | **14.762534** | **0.611238** | 3.576042 |

European analytical prices: call 19.362685; put 14.151462. Exercise premium is the American minus European FDM price on the same grid. At the finest grid, the American call price is 19.362955 and its premium is 0.000003. The American call runtime increases from 0.006705 to 3.936866 seconds across the tested grids.

![European analytical-reference error and American exercise premium across FDM grids](figures/W18_Heston_FDM_Convergence.png)

**Finding:** European call and put errors decline by 99.14% and 92.46% respectively. The last American put price and premium changes are 0.004699 and 0.004568. High-grid pricing is substantially more expensive; grid refinement must be justified by the required tolerance. A grid difference is a diagnostic, not a rigorous error bound.

### GBM limit validation

Set θ = v₀, ρ = 0 and decrease ξ toward zero. Test calls and puts at q = 0%, 2%, 6% (18 scenarios); compare 200 × 200 × 100 Heston FDM against BSM and 4,000-step American CRR.

| ξ | Maximum European error vs. BSM | Maximum American error vs. CRR |
|---:|---:|---:|
| 0.10 | 0.056989 | 0.063353 |
| 0.03 | 0.004343 | 0.012940 |
| 0.01 | 0.002800 | 0.008643 |

**Finding:** Maximum discrepancies decrease as stochastic variance approaches the constant-variance limit. These discrepancies include both model-limit differences and numerical error; they do not establish an exact FDM error bound.

### Pricing bounds

Test 18 scenarios: call/put × K/S ∈ {0.8, 1.0, 1.2} × q ∈ {0%, 2%, 6%}, using the baseline Heston parameters and the 200 × 200 × 100 grid.

| Check | Passed |
|:---|---:|
| American ≥ European FDM (within 10⁻⁶) | 18/18 |
| American ≥ intrinsic value (within 10⁻⁶) | **17/18** |
| No-dividend call premium ≤ 10⁻⁴ in absolute value | 3/3 applicable cases |

**Failed case:** Put, K/S = 1.2, q = 0%; American price 47.941898 versus intrinsic 47.942001 (shortfall 0.000103). Retain this as a regression test; investigate grid/interpolation effects and enforce an explicit production lower-bound check. The failure is not removed from the results.

## 3. BAW–Heston Hybrid Pricing Benchmark

### Experimental design

W17 assessed BAW against constant-volatility CRR. W18 tests whether the BAW early-exercise premium remains useful under stochastic volatility. The fast American approximation equals the European analytical Heston price plus the BAW premium; the latter is the BAW American price minus BSM European price, using σ = √v₀.

| Parameter | Grid |
|:---|:---|
| Option type | Call, put |
| K/S | 0.8, 1.0, 1.2 |
| Nominal maturity | 0.25, 1, 2 years |
| Continuous dividend yield | 0%, 2%, 6% |
| Initial volatility | 20%, 40% |
| Vol-of-vol ξ | 0.15, 0.60 |
| Fixed parameters | S₀ = 239.7100067; r = 4%; κ = 2; ρ = −0.6; θ = v₀ |
| Total | **216 scenarios** |

Maturities use rounded calendar days / 365 consistently across methods. The reference starts with 100 × 100 × 50 and 200 × 200 × 100 FDM grids; refine to 400 × 400 × 200 when American grid change or European analytical discrepancy exceeds one-quarter of tolerance, or hybrid error is within 80–120% of tolerance.

**Tolerance:** ε = max(0.02, 0.002 × |European analytical Heston price|). A reference is stable if both the last American grid change and European analytical discrepancy are ≤ 0.25ε. The empirical hybrid acceptance screen requires a finite valid BAW premium, a stable reference, and absolute hybrid error + twice the last American grid change ≤ ε. The safety margin is empirical, not a mathematical error guarantee.

### Results

| Metric | Result |
|:---|---:|
| Unique scenarios / valid BAW estimates | 216 / 216 |
| Stable references | 210/216 |
| Refined scenarios | 85/216 |
| Hybrid acceptance | **114/216 (52.78%)** |
| Raw hybrid error above tolerance | 87/216 |
| Overall hybrid MAE vs. FDM | 0.146788 |
| Maximum hybrid absolute error | **2.925259** |

| Maturity | Accepted cases | Acceptance rate | Hybrid MAE |
|---:|---:|---:|---:|
| 0.25Y | 61/72 | 84.72% | 0.038326 |
| 1Y | 35/72 | 48.61% | 0.140774 |
| 2Y | 18/72 | 25.00% | 0.261263 |

![BAW versus Heston exercise premiums and normalized hybrid approximation errors](figures/W18_Heston_Premium_Comparison.png)

**Finding:** Longer maturities again show lower acceptance and larger average errors. W17 and W18 have different parameter grids, so their aggregate acceptance rates cannot isolate the effect of stochastic volatility.

### Worst case

| Metric | Value |
|:---|---:|
| Option / K/S / maturity | Put / 1.2 / 1Y |
| σ / ξ / q / r | 20% / 0.60 / 0% / 4% |
| BAW exercise premium | 4.662299 |
| Heston FDM exercise premium | 7.581973 |
| European analytical Heston | 40.354389 |
| Hybrid American price | 45.016688 |
| American FDM reference | 47.941947 |
| Intrinsic value | 47.942001 |
| Absolute hybrid error | **2.925259** |
| Tolerance / last American grid change | 0.080709 / 0.001570 |

**Finding:** The hybrid error is approximately 36.25 times tolerance. The hybrid price is also 2.925313 below intrinsic value. BAW's constant-volatility premium can materially understate the stochastic-volatility exercise premium; greater numerical precision in evaluating the BAW formula alone does not resolve this model approximation risk.

## 4. Heston-specific Pricing Route

### W17 policy transfer

The original W17 conservative decision tree was reconstructed and reproduced all 250 of its original 480 held-out BAW selections. Both W17 policies were then applied unchanged to the 216 Heston scenarios, using their original BSM-based tolerance features.

| Policy | Fast selections | Coverage | Confirmed false-safe | False-safe rate among selections | Unresolved selections |
|:---|---:|---:|---:|---:|---:|
| W17 simple threshold | 86 | 39.81% | 6 | 6.98% | 0 |
| W17 conservative tree | 90 | 41.67% | 8 | 8.89% | 0 |

A confirmed false-safe selection is a fast-route selection with a stable FDM reference that fails the conservative hybrid acceptance screen; it is not necessarily a raw error exceeding tolerance. Both W17 policies fail the Heston transfer test under this criterion.

### New threshold and held-out evaluation

Grouped split by nominal maturity, initial volatility and dividend yield, keeping related calls, puts, strikes and vol-of-vol scenarios together: 120 training, 48 validation and 48 test cases. Candidate thresholds were generated from training premium ratios and selected by maximizing validation coverage subject to zero observed false-safe and unresolved selections on both training and validation.

**Candidate routing rule:** select European analytical Heston + BAW premium only when BAW is valid and its nonnegative estimated premium / ε ≤ **0.1652644815183199**; otherwise use direct American Heston FDM. Here ε uses the European analytical Heston price, unlike the W17 BSM-based denominator. The rule is limited to the tested parameter domain; additional input, price-bound and fallback-convergence guards are required for deployment.

![Heston-specific threshold selection on training and validation data](figures/W18_Heston_Threshold_Selection.png)

| Metric | Result |
|:---|---:|
| Training fast-route coverage | 28.33% |
| Validation fast-route coverage | 25.00% |
| Held-out cases | 48 |
| Hybrid selected | **18 (37.5%)** |
| Direct FDM selected | 30 (62.5%) |
| Observed false-safe / unresolved fast selections | 0/18 / 0/18 |
| Unstable references among fallback cases | **4/30** |
| Policy MAE vs. FDM (all 48) | 0.001018 |
| Policy MAE vs. FDM (18 fast cases only) | 0.002714 |
| Maximum policy error | 0.008173 |
| Maximum selected error / tolerance | 8.12% |

| Estimated runtime on held-out set | Seconds |
|:---|---:|
| All-direct FDM | 95.967686 |
| Hybrid routing | 61.993037 |
| Speedup | **1.5480×** |
| Runtime reduction | **35.40%** |

Runtime is an estimate formed from recorded single-pricing timings, including BAW and European Heston calculations even for fallback cases. It excludes the reference grid search and is not a measured end-to-end production router benchmark. Policy error is measured against the numerical FDM prices; fallback cases contribute zero by construction, including four unresolved references. Zero observed false-safe selections among 18 fast cases does not guarantee future safety.

## 5. Synthetic Heston Calibration Comparison

### Experimental design

Two approaches are compared using the same synthetic American quotes and identical parameter bounds, starting values and unweighted price-residual least-squares optimization:

- **Method A — BAW-adjusted European:** infer constant-volatility American implied volatility through BAW, subtract the BAW exercise premium from the original quote, then calibrate the European analytical Heston engine. All 24 adjustments were valid.
- **Method B — Direct American:** retain original American quotes and fit the American Heston FDM engine (100 × 100 × 50 grid).

Quotes are generated from known Heston parameters using a finer 400 × 400 × 200 American FDM grid. The experiment contains 24 contracts: calls and puts at K/S = 0.85, 0.95, 1.05, 1.15 and nominal maturities 0.25, 1, 2 years; S₀ = 239.7100067, r = 4%, q = 2%. Hold out the entire K/S = 1.05 strike level (6 contracts); fit the remaining 18. No real market quotes or added noise are used.

| Parameter | True | Initial | Lower | Upper |
|:---|---:|---:|---:|---:|
| v₀ | 0.04 | 0.03 | 0.005 | 0.30 |
| θ | 0.05 | 0.06 | 0.005 | 0.30 |
| κ | 2.0 | 1.5 | 0.1 | 10.0 |
| ξ | 0.35 | 0.25 | 0.03 | 1.0 |
| ρ | −0.60 | −0.40 | −0.95 | 0.95 |

### Parameter recovery

| Parameter | True | BAW-adjusted European | Direct American | Absolute error A | Absolute error B |
|:---|---:|---:|---:|---:|---:|
| v₀ | 0.040000 | 0.040410 | 0.039879 | 0.000410 | 0.000121 |
| θ | 0.050000 | 0.049431 | 0.049739 | 0.000569 | 0.000261 |
| κ | 2.000000 | 2.109258 | 2.072312 | 0.109258 | 0.072312 |
| ξ | 0.350000 | 0.365103 | 0.345190 | 0.015103 | 0.004810 |
| ρ | −0.600000 | −0.562937 | −0.615245 | 0.037063 | 0.015245 |

Both optimizers reported successful termination (A: ftol; B: xtol). Direct American calibration recovered all five parameters more closely in this experiment.

### Common-target pricing evaluation

Both estimated parameter sets are repriced using the same American Heston FDM grid (200 × 200 × 100) and compared with the original 400 × 400 × 200 synthetic American quotes. The two optimization objective RMSEs use different targets and are therefore not used for cross-method accuracy comparison.

| Split / metric | BAW-adjusted European | Direct American |
|:---|---:|---:|
| Calibration (18) MAE | 0.044415 | 0.006474 |
| Calibration RMSE | 0.053661 | 0.008457 |
| Calibration max error | 0.100833 | 0.019124 |
| Held-out (6) MAE | 0.027469 | 0.010228 |
| Held-out RMSE | 0.028709 | **0.010457** |
| Held-out max error | 0.038132 | 0.013718 |
| Optimizer runtime (s) | 0.820225 | 83.853365 |
| Function evaluations (reported by optimizer) | 8 | 16 |

![Synthetic parameter recovery and common-target American pricing RMSE](figures/W18_Heston_Calibration_Comparison.png)

**Finding:** Direct American calibration reduces held-out RMSE by 63.58% but requires approximately 102.2 times the optimization runtime. The faster European route remains a candidate for initial parameter estimation; using its result to warm-start direct calibration is a proposed optimization, not a tested result. Runtime excludes BAW quote preprocessing. This single noise-free synthetic experiment with one initial point and six held-out quotes does not establish real-market calibration accuracy or global parameter identifiability. FDM grid differences also contribute to residual errors.

## 6. Mentor Connection, Limitations & Next Priorities

| December 10 mentor direction | W18 response |
|:---|:---|
| Determine BAW applicability and select an evidence-based routing threshold. | Tested the W17 rules under stochastic volatility, identified transfer failures, and selected a Heston-specific candidate threshold with held-out evaluation. |
| Pursue both European-equivalent quote adjustment and direct American Heston pricing/calibration. | Completed two-dimensional FDM integration and a controlled synthetic comparison of both calibration routes. Actual JPM calibration remains open. |
| Begin engineering closeout, including latency, testing report, automated deployment and frontend. | Recorded grid and pricing timings; identified numerical regression cases and a candidate routing configuration. Full engineering review and implementation remain pending. |

**Next priorities:**

- Resolve the intrinsic-value violation and six unstable hybrid references; preserve failures and test finer-grid fallback behavior.
- Review the entire repository before restructuring. Identify reusable pricing modules, duplicated code, numerical and integration tests, end-to-end latency and memory requirements, dependency/environment configuration, automated setup and frontend gaps.
- Validate the candidate router on a wider independent Heston parameter set before deployment; add explicit out-of-domain and unresolved-reference handling.
- Assess whether real JPM quote quality and maturity coverage support stable calibration; retain both calibration methods. Asian ML training and high-precision Asian label generation remain incomplete.
- Prepare final test report, reproducible launch/deployment script, frontend integration and documentation after engineering audit. No production-ready system or completed real-market calibration is claimed.

## Reproducibility and Source Files

- [W18_American_Heston_FDM.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W18_American_Heston_FDM.ipynb)
- [W18_Heston_Calibration_Comparison.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W18_Heston_Calibration_Comparison.ipynb)
- [Processed CSVs](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/02_Data/processed): `W18_Heston_FDM_Convergence.csv`, `W18_Heston_FDM_GBM_Validation.csv`, `W18_Heston_FDM_Bounds.csv`, `W18_Heston_Hybrid_Benchmark.csv`, `W18_W17_Policy_Transfer_Summary.csv`, `W18_Heston_Threshold_Search.csv`, `W18_Heston_Policy_Summary.csv`, `W18_Heston_Policy_Heldout.csv`, `W18_Hybrid_Runtime_Summary.csv`, `W18_Synthetic_American_Quotes.csv`, `W18_Calibration_Adjusted_Quotes.csv`, `W18_Heston_Calibration_Parameters.csv`, `W18_Parameter_Recovery.csv`, `W18_Calibration_Pricing_Evaluation.csv`, `W18_Calibration_Error_Summary.csv`.
- [Original figures](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/04_Reports/weekly/figures): four original PNG filenames are retained in relative links. Place this report in `04_Reports/weekly/` to render them in the repository.
- Verification: both notebooks completed; all four embedded plots were inspected. Independently recomputed 216 hybrid errors/acceptance labels, held-out pricing and runtime statistics, and calibration MAE/RMSE from stored CSVs. Full QuantLib FDM calculations and optimization were not independently rerun. The Jupyter output-flush warnings did not prevent completion. The Markdown references the original PNGs; they are not embedded in this download.
