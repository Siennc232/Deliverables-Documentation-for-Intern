---
---
---

# W15–W16 — Combined Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM historical reference; synthetic Heston Asian options and constant-volatility American vanilla options\
**Report date:** December 9, 2026\
**Scope:** Heston arithmetic Asian Monte Carlo pricing, label-precision diagnostics, BAW–CRR comparison, and preliminary one-dimensional finite difference validation

## 1. Executive Summary

- **W15 — Exotic pricing:** Implemented a European arithmetic Asian call pricer under Heston with 12 fixed monitoring dates, full-truncation Euler simulation, antithetic sampling and a pilot-estimated control variate. The baseline price was **11.82643 USD/share**, with a 95% sampling interval of **[11.68028, 11.97257]**.
- **W15 — Numerical validation:** In the constant-volatility limit, the simulated geometric Asian price agreed with its analytical benchmark (z = **−0.538**). Increasing production paths from 4,096 to 65,536 reduced the standard error by **4.05×**, consistent with Monte Carlo sampling convergence.
- **W15 — Label quality:** Only **3/15** sensitivity cases met the provisional 0.1% relative sampling half-width criterion. Deep out-of-the-money calls reached **6.13%–9.56%**, indicating that a fixed path budget cannot ensure comparable relative label precision.
- **W16 — American pricing:** Compared the Barone–Adesi and Whaley (BAW) approximation with CRR binomial trees across **168** scenarios. Early exercise premium MAE was **0.04653 USD/share**; maximum absolute error was **0.21011 USD/share**.
- **W16 — Price adjustment:** In the worst tested case, the American price error was **0.53%**, but the early exercise premium error was **4.91%**. Subtracting the BAW premium from the CRR American price introduced a positive European-equivalent price error of **0.21011 USD/share**.
- **FDM pilot:** Validated QuantLib's one-dimensional Black–Scholes finite difference engine against analytical European prices and CRR American prices. At a 400 × 400 grid, the baseline American put difference was **0.00151 USD/share**. Two-dimensional American Heston pricing remains open.

## 2. W15 — Heston Asian Option Pricing and Benchmark Design

**Contract:** European fixed-strike arithmetic Asian call, with 12 equally spaced observations from T/12 to T (excluding the initial spot). The payoff at maturity is `max(A − K, 0)`, where `A = (S₁ + … + S₁₂)/12`. The price is the discounted risk-neutral expected payoff.

**Baseline inputs:** Historical JPM reference values retained from W06–W14; Heston parameters are synthetic, not market-calibrated.

| Parameter                           |                      Value |
|:------------------------------------|---------------------------:|
| Spot S₀ and strike K                |      239.7100067 USD/share |
| Maturity T                          |                     1 year |
| Risk-free rate r                    |                      4.16% |
| Continuous dividend yield q         |                  1.918985% |
| Initial and long-run variance v₀, θ | 0.03484465 (approximately) |
| Mean reversion κ                    |                       2.00 |
| Volatility of variance ξ            |                       0.35 |
| Spot–variance correlation ρ         |                      −0.60 |
| Monitoring dates                    |                         12 |

**Implementation:** Simulated Heston spot and variance jointly using full-truncation Euler. Antithetic pair averages were used as independent sampling units for standard error estimation. The control variate is the discounted arithmetic average, whose risk-neutral expectation is known. Its coefficient β is estimated using separate pilot paths rather than the production sample. Monitoring dates are held fixed when the simulation grid changes.

### Baseline result

| Metric                                            |               Result |
|:--------------------------------------------------|---------------------:|
| Production paths / pilot paths                    |       16,384 / 4,096 |
| Euler steps                                       |                  252 |
| Raw antithetic price                              |             11.78225 |
| Control-adjusted price                            |         **11.82643** |
| Raw / adjusted standard error                     |    0.07762 / 0.07457 |
| Approx. 95% sampling interval                     | [11.68028, 11.97257] |
| Relative 95% sampling half-width                  |             1.23578% |
| Control coefficient β                             |              0.22388 |
| Variance reduction factor (raw SE / adjusted SE)² |             1.08366× |

*Prices and standard errors are in USD/share. Sampling intervals do not include time-discretization bias.*

### GBM limit validation

Set ξ = 0 and θ = v₀ so the variance remains constant. Compare the simulated geometric Asian call with its discrete-monitoring analytical GBM price; geometric and arithmetic payoffs use the same monitoring dates.

| Metric                                              |       Result |
|:----------------------------------------------------|-------------:|
| Analytical geometric Asian price                    |     11.64875 |
| Simulated geometric Asian price                     |     11.62191 |
| Geometric price standard error                      |      0.04990 |
| Standardized difference (MC − analytical) / SE      | **−0.53791** |
| Simulated arithmetic Asian price (control-adjusted) |     12.03034 |

**Finding:** The geometric reference falls within the approximate 95% sampling interval, supporting the simulation and monitoring implementation in the GBM limit. This is not an independent validation of the stochastic-volatility arithmetic Asian price.

## 3. W15 — Sampling Precision, Time-step Sensitivity and Label Quality

### Path-count experiment (252 steps; 12 monitoring dates)

| Production paths | Price | Standard error | Relative 95% half-width | Variance reduction factor |
|--------------:|--------------:|--------------:|--------------:|--------------:|
| 4,096 | 11.75116 | 0.14898 | 2.48491% | 1.09019× |
| 16,384 | 11.71421 | 0.07452 | 1.24680% | 1.11243× |
| 65,536 | 11.75347 | 0.03676 | **0.61309%** | 1.10323× |

![W15 Asian Monte Carlo path-count convergence](figures/W15_Asian_Path_Count.png)

- A 16× increase in paths reduced SE by 4.05×, consistent with the expected inverse-square-root sampling rate.
- At 65,536 paths, the baseline still misses the provisional 0.1% relative sampling half-width criterion. With unchanged variance, extrapolation suggests approximately 2.46 million production paths would be needed; this is not a measured requirement.
- The current control variate provides modest variance reduction near the money; increasing paths alone may be inefficient for label generation.

### Time-step experiment (65,536 production paths; 12 monitoring dates)

| Euler steps |    Price | Standard error | Approx. 95% sampling interval |
|------------:|---------:|---------------:|:------------------------------|
|          48 | 11.82023 |        0.03738 | [11.74697, 11.89349]          |
|          96 | 11.78684 |        0.03728 | [11.71378, 11.85990]          |
|         192 | 11.75543 |        0.03712 | [11.68269, 11.82818]          |
|         384 | 11.78507 |        0.03717 | [11.71221, 11.85792]          |

![W15 Asian Monte Carlo time-step sensitivity](figures/W15_Asian_Time_Steps.png)

**Finding:** The largest observed price difference is 0.06480 USD/share (48 vs. 192 steps), or approximately 1.23 combined standard errors under independent sampling. No clear discretization difference is resolved at this sampling precision; Euler bias is not certified negligible. A coupled coarse/fine simulation would provide a more sensitive diagnostic.

### Sensitivity experiment — 15 synthetic cases

Vary K/S across 0.8, 0.9, 1.0, 1.1 and 1.2 and ξ across 0.15, 0.35 and 0.65. Each case uses 32,768 production paths, 4,096 pilot paths and 252 steps. All other baseline parameters are fixed; common random seeds support parameter comparisons.

| K/S | Price (ξ = 0.35) | SE (ξ = 0.35) | Relative 95% half-width across ξ | Cases meeting 0.1% criterion |
|--------------:|--------------:|--------------:|:--------------|--------------:|
| 0.8 (ITM) | 49.31524 | 0.01640 | 0.04763%–0.09020% | 3/3 |
| 0.9 (ITM) | 28.33043 | 0.03410 | 0.23592%–0.24719% | 0/3 |
| 1.0 (ATM) | 11.72286 | 0.05213 | 0.77757%–0.97935% | 0/3 |
| 1.1 (OTM) | 2.77014 | 0.03664 | 2.49464%–2.90998% | 0/3 |
| 1.2 (deep OTM) | 0.33181 | 0.01321 | **6.12848%–9.56176%** | 0/3 |

![W15 Heston Asian option sensitivity](figures/W15_Asian_Sensitivity.png)

- All 15 tested prices are positive; the call price decreases with strike at each ξ. The effect of ξ differs by moneyness in this parameter grid.
- Control variate effectiveness is also state-dependent: variance reduction is **5.14×–15.59×** at K/S = 0.8, but only **1.05×–1.10×** at K/S = 1.2.
- At K/S = 1.2 and ξ = 0.65, the price is 0.25973 USD/share, SE is 0.01267, and the approximate relative 95% half-width is 9.56176%.

**Research implication:** A fixed path count produces materially different relative label precision across the contract domain. Before large-scale Asian ML training, improve the reference estimator, consider a combined absolute/relative tolerance for near-zero prices, and allocate paths according to achieved precision. The 0.1% threshold is a provisional sampling diagnostic carried forward from the earlier label audit, not a universal requirement for all Asian options or a bound on total numerical error.

## 4. W16 — BAW Approximation vs. CRR American Pricing

**Objective:** Following the mentor's December 2 suggestion, evaluate whether the BAW American option approximation provides sufficiently accurate early exercise premiums for a potential American-to-European price adjustment.

**Experimental design:** Reused the W14 constant-volatility setup (S₀ = 239.7100067, T = 1, r = 4.16%, σ = 18.666722%). Tested calls and puts, 21 strike-to-spot ratios from 0.8 to 1.2 in increments of 0.02, and four continuous dividend yields (0%, 2%, 4%, 6%): **168 synthetic scenarios**. Used QuantLib 1.44's BAW approximation; independently implemented CRR backward induction at 2,000 and 4,000 steps. CRR 4,000 serves as a numerical benchmark, not an exact analytical American price.

**Definitions:**

- BAW premium = BAW American price − analytical BSM European price.
- CRR premium = CRR American price − CRR European price, both on the same grid.
- Signed premium error = BAW premium − CRR premium.
- CRR premium grid change = absolute difference between 2,000- and 4,000-step CRR premiums.
- Premium MAE = mean absolute premium error across the relevant scenarios.

### Full benchmark summary

| Option | Dividend yield | American price MAE | Premium MAE | Maximum premium error | Mean signed premium error | Maximum CRR premium grid change |
|:----------|----------:|----------:|----------:|----------:|----------:|----------:|
| Call | 0% | 0.00050 | ≈ 0 | ≈ 0 | ≈ 0 | 0 |
| Call | 2% | 0.00312 | 0.00316 | 0.00936 | +0.00316 | 0.000001 |
| Call | 4% | 0.03732 | 0.03733 | 0.05193 | +0.03290 | 0.000284 |
| Call | 6% | 0.07377 | 0.07364 | 0.12613 | +0.01216 | 0.001002 |
| Put | 0% | 0.09977 | 0.09995 | **0.21011** | −0.03401 | 0.001101 |
| Put | 2% | 0.07591 | 0.07606 | 0.18539 | −0.02608 | 0.000790 |
| Put | 4% | 0.03412 | 0.03431 | 0.04872 | +0.02402 | 0.000296 |
| Put | 6% | 0.04775 | 0.04783 | 0.11093 | +0.04783 | 0.000023 |

*All errors are USD/share; each group contains 21 scenarios. Maximum errors are absolute values.*

![W16 BAW–CRR call premium comparison](figures/W16_BAW_CRR_call_Premium.png)

![W16 BAW–CRR put premium comparison](figures/W16_BAW_CRR_put_Premium.png)

![W16 call premium signed error](figures/W16_BAW_CRR_call_Error.png)

![W16 put premium signed error](figures/W16_BAW_CRR_put_Error.png)

- Overall premium MAE: **0.04653 USD/share**; maximum absolute premium error: **0.21011 USD/share**.
- Maximum CRR premium grid change: **0.00110 USD/share**. The largest BAW–CRR difference is approximately 191 times this maximum grid change; the comparison is not a rigorous bound on CRR numerical error.
- For non-dividend-paying calls, both premium estimates are zero to numerical precision. The original BAW values around 10⁻¹⁴ are floating-point noise, not negative economic premiums.
- BAW does not have a uniform error direction across option type, moneyness or dividend yield. The approximation is fastest in this implementation: median recorded American pricing time was approximately **0.103 ms** for BAW versus **72.260 ms** for CRR 4,000 (about **699×** faster; hardware- and implementation-dependent, no controlled equal-accuracy runtime study).

## 5. W16 — American-to-European Price Adjustment

**Synthetic experiment:** Treat the CRR American price as a proxy for an observed American quote, then subtract the BAW premium. Compare the adjusted value with the corresponding European CRR price. The resulting adjustment error is exactly the negative of the signed premium error by construction; this is not an independent empirical test.

### Largest observed premium error — put, K/S = 1.16, q = 0%

| Metric                               |     USD/share |
|:-------------------------------------|--------------:|
| CRR American price                   |     39.612110 |
| BAW American price                   |     39.402397 |
| CRR European price                   |     35.330664 |
| CRR early exercise premium           |      4.281446 |
| BAW early exercise premium           |      4.071332 |
| Signed premium error                 | **−0.210114** |
| CRR premium grid change              |      0.000298 |
| American price minus BAW premium     |     35.540778 |
| European-equivalent adjustment error | **+0.210114** |

- American total price relative error: **0.53%**.
- Early exercise premium relative error: **4.91%**.
- BAW underestimates the early exercise premium in this scenario, so subtracting it overestimates the European-equivalent price.

**Research implication:** Accurate approximation of the American total price does not guarantee accurate estimation of its early exercise premium. Using BAW to adjust market quotes may introduce contract-dependent errors into the European Heston calibration objective. The experiment quantifies this mechanism under constant volatility and continuous dividends; it does not quantify actual JPM calibration bias under stochastic volatility or discrete dividends.

## 6. Preliminary One-Dimensional Finite Difference Validation (W17 Preparation)

**Method:** Used QuantLib's `FdBlackScholesVanillaEngine` under the W14 historical baseline (S = K = 239.7100067, T = 1, r = 4.16%, q = 1.918985%, σ = 18.666722%). Increased time and spatial grid sizes together; compared European FDM prices with analytical BSM and American FDM prices with CRR 4,000. This is a library-engine validation, not an independently developed PDE solver.

| Time × space grid | European call error | European put error | American call difference | American put difference | FDM put premium |
|:-----------|-----------:|-----------:|-----------:|-----------:|-----------:|
| 50 × 50 | 0.046647 | 0.018132 | 0.047735 | 0.028264 | 0.533793 |
| 100 × 100 | 0.011417 | 0.004444 | 0.012505 | 0.010341 | 0.565403 |
| 200 × 200 | 0.002825 | 0.001100 | 0.003913 | 0.004006 | 0.575082 |
| 400 × 400 | **0.000703** | **0.000274** | **0.001791** | **0.001509** | **0.578405** |

*All prices and absolute differences are in USD/share. CRR comparison incorporates CRR's own numerical error.*

![One-dimensional FDM grid-refinement diagnostic](figures/W17_1D_FDM_Pilot_Convergence.png)

**Finding:** Refining the grid reduces European pricing error and American differences against CRR in this baseline. At the finest tested grid, the American put price is 15.389800 USD/share versus 15.391309 from CRR 4,000. This provides a preliminary foundation for two-dimensional Heston FDM with an early exercise constraint; it does not validate a Heston FDM implementation.

## 7. Research Limitations, Mentor Connection & Next Priorities

**December 2 mentor feedback implemented:**

| Mentor recommendation | Action in W15–W16 |
|:-----------------------------------|:-----------------------------------|
| Avoid excessive tuning of tree-based Simple Chooser surrogates toward Fourier-level precision. | Retained W13 benchmark; no additional HGB tuning. |
| Increase priority of Asian options. | Implemented and tested a Heston arithmetic Asian MC estimator; identified state-dependent label precision. |
| Compare BAW approximation with CRR to study American-to-European adjustments. | Completed 168 synthetic scenarios and quantified premium and adjustment errors. |
| Start American Heston pricing with finite differences. | Completed a one-dimensional Black–Scholes FDM pilot; two-dimensional Heston work remains pending. |

**Established:** GBM-limit geometric Asian consistency; sampling-rate behavior; contract-dependent MC precision; BAW–CRR premium discrepancies across the tested grid; preliminary one-dimensional FDM grid refinement.

**Not established:** Independent high-accuracy Heston arithmetic Asian reference prices or negligible discretization bias; Asian ML performance; comparable-accuracy BAW runtime superiority; real-market quote adjustment accuracy; an independently implemented two-dimensional American Heston FDM solver or real JPM market calibration.

**Proposed next steps / questions for mentor:**

1.  **Asian labels:** Given the large relative sampling uncertainty for OTM calls, would a combination of improved control variates, adaptive path allocation and mixed absolute/relative error tolerances be an appropriate next step before producing ML labels? Which numerical precision objective would be most practical for this contract?
2.  **American-to-European adjustment:** BAW is fast but shows material premium approximation error in selected cases. Would you recommend retaining it as an initial quote-adjustment benchmark and screening cases by premium uncertainty, or using a more accurate numerical American pricer before the first European calibration experiment?
3.  **American Heston FDM:** The 1D pilot agrees closely with BSM/CRR after grid refinement. For the 2D Heston problem, would you recommend starting with an existing FDM engine to validate European prices against Fourier, then adding American exercise, before implementing an independent solver? Are there specific numerical schemes or boundary treatments you would prioritize?

**Research status:** W15–W16 are a progress update, with the 1D FDM pilot recorded as W17 preparation. The Asian ML dataset, full label audit and market calibration are future work, not completed results.

## Reproducibility and Source Files

- [W15_Heston_Asian_Pricing.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W15_Heston_Asian_Pricing.ipynb)
- [W16_BAW_CRR_Benchmark.ipynb](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W16_BAW_CRR_Benchmark.ipynb) (includes 1D FDM pilot output)
- [Processed experimental CSVs](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/02_Data/processed): `W15_Asian_GBM_Validation.csv`, `W15_Asian_MC_Convergence.csv`, `W15_Asian_Sensitivity.csv`, `W16_BAW_CRR_Benchmark.csv`, `W16_BAW_CRR_Error_Summary.csv`.
- [Original W15–W16 figures](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/04_Reports/weekly/figures). The relative links preserve the original repository filenames. The portable report bundle includes charts redrawn from the saved numerical results; the zero-dividend call floating-point noise is displayed as zero. The additional FDM chart is generated from the notebook's displayed convergence table; the separate `W17_1D_FDM_Pilot.csv` was not present in the repository when checked.
- Verification scope: recalculated the GBM analytical reference, BAW–CRR error summaries and selected CRR prices; checked notebook outputs and figure consistency. The full stochastic simulation and QuantLib BAW/FDM engines were not independently rerun.
