---
---
---

# W17 — Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM historical reference; synthetic Heston Asian and constant-volatility American vanilla options\
**Report date:** December 10, 2026\
**Scope:** Adaptive Monte Carlo precision control, BAW applicability grid and preliminary pricing-route decision rule

## 1. Executive Summary

- **Asian adaptive Monte Carlo:** Combined absolute and relative sampling tolerances with pilot-based path allocation. Across 15 scenarios, production-mode precision attainment increased from **9/15 to 15/15**, while total runtime increased from 2.018 to 3.645 seconds. Research-mode attainment increased from **3/15 to 9/15**; six cases reached the path cap without meeting tolerance.
- **BAW applicability:** Expanded the constant-volatility benchmark from 168 to **2,400 scenarios**. Of these, **1,811 (75.46%)** passed the empirical premium-error screen. Overall premium MAE was **0.063250 USD/share**; maximum absolute error was **1.067770 USD/share**.
- **Maturity effect:** The empirical pass rate decreased from **97.92% at 0.1 years to 41.88% at 2 years**; premium MAE increased from 0.007105 to 0.208569 USD/share.
- **Pricing-route selection:** A conservative depth-three decision tree selected BAW for **250/480 (52.08%)** held-out scenarios, with **zero observed false-safe selections** under the defined screen. This is a constant-volatility result, not yet a Heston routing rule.

## 2. Asian Option — Adaptive Monte Carlo Precision Control

### Experimental design

**Contract:** European fixed-strike arithmetic Asian call under Heston, with 12 equally spaced monitoring dates (excluding the initial spot), 252 full-truncation Euler steps, antithetic sampling and a pilot-estimated control variate. The payoff is max(A − K, 0), where A is the arithmetic mean of the 12 observed prices.

| Input                               |                   Value |
|:------------------------------------|------------------------:|
| Spot S₀                             |   239.7100067 USD/share |
| Maturity T                          |                  1 year |
| Risk-free rate r                    |                   4.16% |
| Continuous dividend yield q         |               1.918985% |
| Initial and long-run variance v₀, θ |           0.1866672202² |
| Mean reversion κ                    |                     2.0 |
| Correlation ρ                       |                   −0.60 |
| Strike / spot K/S                   | 0.8, 0.9, 1.0, 1.1, 1.2 |
| Vol-of-vol ξ                        |        0.15, 0.35, 0.65 |

The 15 scenarios reuse W15's sensitivity grid. Inputs are historical reference and synthetic parameters, not market-calibrated Heston parameters.

**Precision criterion:** An estimate V̂ passes if its approximate 95% sampling half-width, 1.96 × SE, does not exceed max(absolute tolerance, relative tolerance × \|V̂\|). This allows an absolute tolerance floor for low-priced contracts. It does not bound Euler discretization error or total pricing error.

| Configuration | Absolute tolerance (USD/share) | Relative tolerance | Maximum production paths |
|:-----------------|-----------------:|-----------------:|-----------------:|
| Research | 0.01 | 0.1% | 1,048,576 |
| Production | 0.05 | 0.5% | 262,144 |

**Implementation:** Fixed MC uses 32,768 production paths and 4,096 control-variate pilot paths. Adaptive MC first simulates 8,192 planning paths plus 4,096 control-variate pilot paths. Required antithetic pairs are estimated as planning pairs × (planning half-width / planning tolerance)² × 1.2, rounded up and clipped to the configured range (minimum 2,048 pairs). An independent production simulation uses the allocated paths and a separate 4,096-path control-variate pilot. Reported total paths include planning and both control-variate pilot stages. A cap-hit or failed precision check is retained rather than silently accepted.

### Results

| Metric | Fixed production | Adaptive production | Fixed research | Adaptive research |
|:--------------|--------------:|--------------:|--------------:|--------------:|
| Cases passing / total | 9/15 | **15/15** | 3/15 | **9/15** |
| Pass rate | 60% | **100%** | 20% | **60%** |
| Mean half-width / tolerance | 0.8793 | 0.8145 | 4.3965 | 1.0983 |
| Maximum half-width / tolerance | 1.9643 | 0.9849 | 9.8213 | 1.7381 |
| Mean production paths | 32,768 | 46,459 | 32,768 | 540,219 |
| Total simulated paths | 552,960 | 942,652 | 552,960 | 8,349,052 |
| Total runtime (s) | 2.018275 | 3.644940 | 2.018275 | 38.976877 |
| Median runtime per case (s) | 0.135666 | 0.169155 | 0.135666 | 1.877197 |
| Path cap hits | 0 | 0 | 0 | 6 |

*The same fixed-path calculation is evaluated under both tolerance configurations; the two fixed-mode runtime totals should not be added.*

![Production-mode precision and total paths](figures/W17_Asian_Adaptive_production.png)

![Research-mode precision and total paths](figures/W17_Asian_Adaptive_research.png)

![Precision attainment versus total runtime](figures/W17_Asian_Precision_Runtime.png)

### Research-mode failures

| K/S |    ξ | Sampling half-width | Allowed half-width | Half-width / tolerance |
|----:|-----:|--------------------:|-------------------:|-----------------------:|
| 1.0 | 0.15 |            0.020832 |           0.011985 |               1.738137 |
| 1.0 | 0.35 |            0.018156 |           0.011755 |               1.544555 |
| 1.0 | 0.65 |            0.015258 |           0.011155 |               1.367820 |
| 1.1 | 0.15 |            0.015057 |           0.010000 |               1.505708 |
| 1.1 | 0.35 |            0.012806 |           0.010000 |               1.280562 |
| 1.1 | 0.65 |            0.010334 |           0.010000 |               1.033378 |

All six failures used 1,048,576 production paths. The absolute tolerance floor means the deepest OTM contracts are no longer necessarily the most computationally demanding.

**Findings:** Production attainment improved by 40 percentage points at an 80.6% increase in total runtime. Research attainment also improved by 40 percentage points, but the tighter target remained infeasible within the tested cap for six scenarios. Adaptive allocation improves precision attainment, not demonstrated same-precision speed. The production configuration is a candidate for deployment; research-mode failures must not be treated as high-precision ML labels. Independent repetitions and a separate discretization audit remain necessary before a production guarantee can be made.

## 3. BAW — Expanded Applicability Grid

### Experimental design

Compared the Barone–Adesi and Whaley (BAW) American vanilla approximation (QuantLib 1.44) with Cox–Ross–Rubinstein (CRR) binomial trees under identical constant-volatility and continuous-dividend assumptions. The spot is fixed at 239.7100067 USD/share. The nominal maturities are rounded to an integer number of days and matched across methods using Actual/365 Fixed.

| Dimension          | Values                     |
|:-------------------|:---------------------------|
| Option type        | Call, Put                  |
| K/S                | 0.8, 0.9, 1.0, 1.1, 1.2    |
| Dividend yield q   | 0%, 2%, 4%, 6%             |
| Nominal maturity T | 0.1, 0.25, 0.5, 1, 2 years |
| Volatility σ       | 10%, 20%, 40%, 60%         |
| Risk-free rate r   | 1%, 4%, 7%                 |
| Total              | **2,400 scenarios**        |

**Error definition:** BAW premium = American BAW − European BSM. CRR premium = American CRR − European CRR, with the same tree grid for both. The signed premium error is BAW premium − CRR premium. Subtracting the BAW premium from a synthetic CRR American quote produces an equal and opposite European-equivalent adjustment error.

**Empirical acceptance screen:** Let ε = max(0.02 USD/share, 0.002 × \|European BSM price\|). CRR premiums are compared at 1,000 and 2,000 steps; cases near the error boundary or with grid change above 0.25ε are refined to 4,000 steps. Let Δ denote the absolute premium difference between the final two grids. A case is labelled BAW Safe if BAW is valid, Δ ≤ 0.25ε, and \|premium error\| + 2Δ ≤ ε. The grid-change buffer is an empirical diagnostic, not a rigorous error bound. These are experimental candidate tolerances, not mentor-specified acceptance thresholds.

### Overall results

| Metric                                     |             Result |
|:-------------------------------------------|-------------------:|
| Unique scenarios                           |              2,400 |
| Valid BAW cases                            |              2,400 |
| CRR grid-stable cases under screen         |              2,400 |
| BAW Safe cases                             | **1,811 (75.46%)** |
| Call safe cases                            | 942/1,200 (78.50%) |
| Put safe cases                             | 869/1,200 (72.42%) |
| Premium MAE (USD/share)                    |           0.063250 |
| Maximum premium absolute error (USD/share) |       **1.067770** |

### Maturity sensitivity

| Nominal maturity (years) | Safe cases / total | Safe rate | Premium MAE (USD/share) |
|-----------------:|-----------------:|-----------------:|-----------------:|
| 0.10 | 470/480 | 97.92% | 0.007105 |
| 0.25 | 445/480 | 92.71% | 0.014015 |
| 0.50 | 394/480 | 82.08% | 0.024331 |
| 1.00 | 301/480 | 62.71% | 0.062230 |
| 2.00 | 201/480 | 41.88% | 0.208569 |

![Call applicability by maturity and volatility](figures/W17_BAW_call_Applicability.png)

![Put applicability by maturity and volatility](figures/W17_BAW_put_Applicability.png)

*Each heatmap cell aggregates 60 scenarios across moneyness, dividend yield and risk-free rate. The displayed percentages are empirical pass rates, not probabilities for market contracts.*

**Finding:** The tested two-year grid has approximately 29.4 times the premium MAE of the 0.1-year grid. At two years and 60% volatility, both call and put pass rates are only 30%. Extending the W16 fixed-maturity study exposes materially larger approximation errors. Maturity alone is not sufficient for routing individual contracts.

### Worst-case analysis

| Parameter / metric                          |                   Value |
|:--------------------------------------------|------------------------:|
| Option type                                 |                     Put |
| K/S                                         |                    1.20 |
| Maturity                                    |                 2 years |
| Volatility / dividend yield / rate          |           60% / 6% / 7% |
| American BAW / CRR price                    | 102.377296 / 101.311107 |
| European BSM / CRR price                    |   96.060397 / 96.061978 |
| BAW / CRR premium                           |     6.316899 / 5.249129 |
| Signed premium error                        |           **+1.067770** |
| Allowed error                               |                0.192121 |
| CRR premium grid change                     |                0.001764 |
| Adjusted European price                     |               94.994208 |
| Signed European-equivalent adjustment error |           **−1.067770** |

*Prices and monetary errors are in USD/share.*

**Finding:** BAW overestimates the premium by 20.34% in this scenario, causing the synthetic European-equivalent quote to be underestimated by 1.067770 USD/share. The premium error is substantially larger than the observed CRR grid change. The maximum error is approximately 5.08 times the W16 maximum (0.210114). This supports screening BAW before using it for quote adjustments; actual stochastic-volatility and market calibration effects remain untested.

## 4. Preliminary BAW Pricing Decision Rule

### Rule design and validation

**Objective:** Select BAW when its premium approximation is empirically within tolerance; otherwise select a reference pricing method. The reference is CRR in W17. Actual premium errors are labels only, never input features at inference.

Grouped split: 1,440 training, 480 validation and 480 held-out test scenarios. Each group contains contracts sharing maturity, volatility, dividend yield and interest rate; groups do not overlap across splits.

- **Rule A — simple threshold:** BAW estimated premium / ε ≤ **0.991449**, selected on training data to maximize coverage subject to zero observed false-safe selections.
- **Rule B — conservative decision tree:** Maximum depth 3, minimum leaf size 30, unsafe/safe class weights 3:1. Inputs are BAW premium/tolerance, premium/American BAW price, option type, K/S, effective maturity, volatility, dividend yield and rate. Only leaves with no unsafe training cases may select BAW. Invalid BAW cases must fall back.
- **Selection criterion:** Zero observed false-safe selections on validation, then maximize validation coverage. A false-safe selection means the policy chooses BAW for a case that fails the empirical acceptance screen.

![Candidate BAW classification tree](figures/W17_BAW_Decision_Tree.png)

*The displayed classifier is not the complete routing policy: the additional training-leaf purity condition is required.*

| Validation metric              | Simple threshold | Conservative tree |
|:-------------------------------|-----------------:|------------------:|
| Cases                          |              480 |               480 |
| BAW selected                   |              220 |           **229** |
| Reference selected             |              260 |               251 |
| BAW coverage                   |           45.83% |        **47.71%** |
| Observed false-safe selections |                0 |                 0 |

The tree adds nine BAW selections on validation (1.875 percentage points). It is selected for the held-out test; the simple rule remains a useful interpretable baseline.

| Held-out metric — selected tree         |             Result |
|:----------------------------------------|-------------------:|
| Cases                                   |                480 |
| BAW selected                            |   **250 (52.08%)** |
| Reference selected                      |       230 (47.92%) |
| Observed false-safe selections          |          **0/250** |
| Maximum selected absolute premium error | 0.106306 USD/share |
| Maximum selected error / tolerance      |             65.84% |

**Finding:** A conservative rule can select BAW for approximately half the held-out constant-volatility grid without observed violations of the predefined screen. Zero observed violations do not establish zero future risk. The threshold/tree must be separately validated against American Heston FDM before being used for stochastic-volatility pricing; no hybrid Heston speedup is claimed in W17.

## 5. Mentor Connection, Limitations & Next Priorities

| December 10 mentor feedback | W17 response / status |
|:-----------------------------------|:-----------------------------------|
| Combine absolute and relative precision; allocate paths by required accuracy; balance research precision with deployment performance. | Implemented two configurable tolerance modes and adaptive path allocation; production candidate passed all 15 tested cases. Six research failures are retained. |
| Map BAW's applicable parameter range. | Completed 2,400 constant-volatility scenarios and quantified premium-error patterns. |
| Develop a decision tree with an evidence-based threshold for BAW versus American Heston. | Established a preliminary constant-volatility threshold and tree; Heston transfer and end-to-end runtime validation remain pending. |
| Pursue both quote-adjusted European and direct American Heston calibration. | Planned for W18; not completed in W17. |
| Begin engineering closeout: latency, testing, deployment script and frontend. | Deferred code refactoring until research modules are validated; final engineering audit will determine required changes. |

**Next priorities:** Validate two-dimensional Heston FDM against European analytical pricing, the GBM limit and grid refinement; test the W17 rule under stochastic volatility; compare the two calibration routes on common synthetic price targets before assessing real market data. Asian ML training and high-precision label generation remain open. No W18 results are included here.

**Mentor question:** Beyond the requested test report, one-click deployment script and frontend, are there specific final acceptance criteria or documentation requirements for delivery?

## Reproducibility and Source Files

- [W17_Asian_Adaptive_MC.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W17_Asian_Adaptive_MC.ipynb)
- [W17_BAW_Applicability_Grid.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W17_BAW_Applicability_Grid.ipynb)
- [Processed experimental CSVs](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/02_Data/processed): `W17_Asian_Adaptive_MC_Benchmark.csv`, `W17_Asian_Adaptive_MC_Summary.csv`, `W17_BAW_Applicability_Grid.csv`, `W17_BAW_Applicability_Summary.csv`, `W17_BAW_Threshold_Search.csv`, `W17_BAW_Policy_Validation.csv`, `W17_BAW_Policy_Heldout_Test.csv`, `W17_BAW_Policy_Test_Summary.csv`.
- [Original W17 figures](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/04_Reports/weekly/figures). Relative image links retain original repository filenames; place this report under `04_Reports/weekly/` to render them in GitHub.
- Verification: independently recomputed CSV counts, precision and runtime summaries, all 2,400 BAW acceptance labels, premium/adjustment identities and held-out selection metrics. Full stochastic simulations and CRR/BAW engine runs were not independently repeated. The saved BAW notebook output ends at 2,000/2,400, although the complete 2,400-row CSV and downstream outputs exist; restore/re-save the later notebook cells from the existing checkpoint for reproducibility. Original PNG presence was confirmed; the six image files are referenced, not embedded in this Markdown download.
