---
---
---

# W13–W14 — Combined Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM historical reference; synthetic European Simple Chooser under Heston; listed JPM vanilla options\
**Report updated:** December 1, 2026 (Chicago time)\
**Scope:** Vectorized Fourier pricing, ML accuracy–runtime benchmarking, American option pricing, and preliminary market data screening

## 1. Executive Summary

- **W13 — Numerical efficiency:** Implemented a batched Lewis Fourier pricer using Gauss–Legendre quadrature. With 128 nodes, test MAE was **0.00008395 USD/share**, compared with **0.98539 USD/share** for the Fourier-trained HGB surrogate.
- **W13 — Runtime:** Vectorized Fourier was faster than both HGB models at batch sizes of 1–100. At 10,000 valuations, Fourier-trained HGB was **2.37× faster**, but retained substantially larger approximation error.
- **W14 — American pricing:** Validated a CRR binomial tree against European BSM. At 2,000 steps, European pricing error was **0.00218 USD/share**; the baseline American put early exercise premium was **0.58180 USD/share**.
- **W14 — Sensitivity:** Across **168** scenarios, early exercise premiums varied with dividend yield, moneyness, and option type.
- **Market data:** The notebook recorded **484** JPM option records, including **193** passing an initial bid–ask spread screen. Real-market Heston calibration remains pending.

## 2. W13 — Vectorized Fourier Implementation and Numerical Validation

**Method:** Preserved the W11–W12 Heston characteristic function and European Simple Chooser decomposition. Replaced scalar adaptive Lewis integration with batched Gauss–Legendre quadrature (upper integration cutoff: 240).

**Experimental controls:** Original 1,000 W06 scenarios; unchanged train/validation/test/stress splits (600/150/150/100); original W07 and W12 HGB models; common W11 P1/P2 Fourier reference. The HGB runtime includes BSM reconstruction and model prediction.

### Quadrature selection — validation set (n = 150)

| Nodes | MAE (USD/share) | Maximum relative error | Meets provisional 0.01% tolerance |
|:----------------|----------------:|----------------:|:------------------:|
| 64 | 0.38750337 | 2.101179% | No |
| **128** | **0.00008399** | **0.000459%** | **Yes** |
| 256 | 0.00000079 | 0.00000286% | Yes |
| 512 | 0.00000079 | 0.00000286% | Yes |

- Selected 128 nodes using validation only; no test-set tuning.
- Maximum relative discrepancy on test and stress: **0.000449%** and **0.000218%**, respectively.
- The tolerance measures agreement with the W11 reference, not a rigorous bound on absolute Heston pricing error.

## 3. W13 — ML vs. Fourier Accuracy–Runtime Benchmark

### Pricing accuracy

| Method | Test MAE | Test RMSE | Test P90 relative error | Stress MAE |
|:--------------|--------------:|--------------:|--------------:|--------------:|
| P1/P2 Adaptive | ≈ 0 | ≈ 0 | ≈ 0% | ≈ 0 |
| Lewis Adaptive | 0.00000078 | 0.00000084 | 0.00000227% | 0.00000155 |
| **Lewis Vectorized** | **0.00008395** | **0.00008507** | **0.00027485%** | **0.00009490** |
| ML MC-trained | 1.02538 | 1.45225 | 5.75824% | 1.62941 |
| ML Fourier-trained | 0.98539 | 1.40231 | 5.45605% | 1.59366 |

*MAE and RMSE in USD/share against W11 Fourier prices; P1/P2 is a reference-method consistency check. HGB MAEs reproduce W12; its 3.90% point improvement remains statistically unestablished.*

### Runtime comparison

| Batch size | P1/P2 Adaptive (ms) | Lewis Adaptive (ms) | Lewis Vectorized (ms) | ML MC-trained (ms) | ML Fourier-trained (ms) |
|-----------:|-----------:|-----------:|-----------:|-----------:|-----------:|
| 1 | 2.541 | 1.923 | **0.178** | 1.600 | 1.815 |
| 10 | 19.282 | 16.157 | **0.375** | 1.561 | 1.552 |
| 100 | 181.454 | 171.835 | **2.499** | 3.100 | 2.957 |
| 250 | 461.737 | 406.203 | 6.082 | 5.550 | **5.533** |
| 1,000 | — | — | 25.058 | **14.352** | 14.394 |
| 10,000 | — | — | 255.422 | **99.320** | 107.913 |

*Median warm-run latency on macOS ARM64; scikit-learn 1.9.1; single-thread pool limit; five repeats for adaptive methods and 20 for batched methods. Batches above 250 reuse held-out scenarios for timing only. Dashes indicate unmeasured configurations.*

![W13 pricing runtime benchmark](figures/W13_Runtime_Benchmark.png)

![W13 pricing throughput](figures/W13_Throughput_Benchmark.png)

![W13 accuracy–runtime trade-off](figures/W13_Accuracy_Runtime_Tradeoff.png)

*Trade-off figure: full test-set MAE versus runtime for 100 mixed test/stress valuations; P1/P2 MAE is floored at 10⁻¹⁴ for log-scale visualization.*

**Key findings:**

- At batch size 100, vectorized Lewis reduced adaptive Lewis runtime by **68.76×** and was **1.18× faster** than Fourier-trained HGB.
- Observed runtime crossover between batch sizes **100 and 250**; the exact crossover was not measured.
- At batch size 10,000, vectorized Lewis achieved approximately **39,151 valuations/sec**, versus **92,668 valuations/sec** for Fourier-trained HGB.
- Vectorized Lewis test MAE was approximately **11,700× smaller** than Fourier-trained HGB test MAE.
- Fourier-trained HGB test median relative error was **1.61%** (P90: **5.46%**); the previously discussed 1% ML accuracy objective is not yet met under these summaries.

**Interpretation:** For the current Simple Chooser, optimized Fourier offers both higher numerical accuracy and lower latency at small batch sizes. ML provides a large-batch throughput advantage at substantially higher error. Comparable-accuracy computational superiority has not been established; label generation, training costs, memory and break-even analysis remain open.

## 4. W14 — European and American Pricing Benchmark

**Method:** Implemented European BSM and CRR pricing with backward induction and early exercise. Baseline inputs: S = K = 239.7100, T = 1 year, r = 4.16%, q ≈ 1.919%, σ ≈ 18.667%. These are historical research inputs, not the current JPM market snapshot.

### CRR convergence to European BSM

| Tree steps | Absolute European pricing error (USD/share) |
|-----------:|--------------------------------------------:|
|         25 |                                    0.168978 |
|         50 |                                    0.086847 |
|        100 |                                    0.043480 |
|        250 |                                    0.017405 |
|        500 |                                    0.008705 |
|      1,000 |                                    0.004353 |
|      2,000 |                                **0.002177** |

*The call and put error curves overlap at the displayed scale. The original convergence figure is embedded in the [W14 notebook](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W14_American_Option_Pricing.ipynb); no standalone PNG was found in the weekly figures directory.*

### Baseline early exercise premium (2,000 steps)

| Option | European CRR | American CRR | Early exercise premium |
|:-------|-------------:|-------------:|-----------------------:|
| Call   |    20.020166 |    20.020167 |             ≈ 0.000001 |
| Put    |    14.808944 |    15.390744 |           **0.581801** |

*All prices in USD/share. Premium = American CRR − European CRR on the same time grid.*

- European pricing error fell by **98.71%** between 25 and 2,000 steps in the baseline case.
- The baseline put premium was approximately **3.93%** of its European CRR price.
- These results validate the constant-volatility benchmark under the tested assumptions; they do not establish American Heston pricing accuracy.

## 5. W14 — Early Exercise Premium Sensitivity

**Design:** 168 scenarios = 2 option types × 4 continuous dividend yields (0%, 2%, 4%, 6%) × 21 strike-to-spot ratios (K/S = 0.8–1.2); 1,000 CRR steps.

| Dividend yield | ATM call premium | ATM put premium | Maximum call premium | Maximum put premium |
|--------------:|--------------:|--------------:|--------------:|--------------:|
| 0% | 0.000000 | 1.009095 | 0.000000 | 5.725079 |
| 2% | 0.000001 | 0.565615 | 0.000191 | 3.054429 |
| 4% | 0.123454 | 0.180791 | 0.886246 | 1.062960 |
| 6% | 0.591567 | 0.004538 | 3.687030 | 0.071289 |

*USD/share; maxima are over the tested moneyness grid, not all possible contracts.*

![W14 American call early exercise premium](figures/W14_call_Exercise_Premium.png)

![W14 American put early exercise premium](figures/W14_put_Exercise_Premium.png)

**Key findings:**

- Non-dividend-paying American calls showed zero early exercise premium under positive rates.
- Higher dividend yield increased call premiums and reduced put premiums over the tested grid.
- Early exercise value varied materially with moneyness; it cannot be represented by a single uniform price adjustment.

**Interpretation:** Directly calibrating a European Heston model to American quotes risks attributing early exercise value to stochastic-volatility parameters. A CRR-based adjustment is a candidate approximation, not a validated conversion for real JPM quotes; discrete dividend treatment and American Heston pricing remain to be addressed.

## 6. W14 — Preliminary JPM Market Data Preparation

| Item | Observed result |
|:-----------------------------------|-----------------------------------:|
| Snapshot date (Chicago time) | December 1, 2026 |
| Available expiration dates | 15 |
| Expirations collected | 6 (Dec. 4, 2026–Jan. 8, 2027) |
| Option records retrieved | **484** |
| Valid bid–ask records | **287 (59.3%)** |
| Passed initial relative spread ≤ 20% screen | **193 (39.9% of all records)** |

**Screen:** Positive bid, ask ≥ bid, finite relative spread; mid = (bid + ask)/2; provisional spread threshold = 20% of mid.

- Extend maturity coverage beyond the first six short-dated expirations.
- Capture contemporaneous spot, risk-free term structure, dividend schedule, and quote timing; retrieval time is not a verified quote timestamp.
- The counts are recorded in the notebook output. The raw snapshot CSV was not found in the repository during review and must be preserved and checked before calibration.
- **No real-market calibration has been performed.**

## 7. Research Limitations, Mentor Connection & Next Priorities

**Mentor feedback implemented:** Following the November 23 discussion, compared ML with an optimized conventional pricer and established an American/European pricing benchmark as preparation for market calibration.

**Established:** Held-out Fourier numerical consistency; batch-dependent runtime trade-off; CRR convergence; early exercise sensitivity; preliminary JPM quote collection.

**Not established:** Comparable-accuracy ML speed advantage; training/label-generation and memory costs; amortized break-even point; American Heston pricing; validated American-to-European quote adjustment; market-calibrated parameters; hedging-grade Greeks.

**Three questions for the next mentor discussion:**

1.  **Comparable-accuracy efficiency:** Should we further improve the Simple Chooser HGB toward a common error tolerance and complete memory/setup-cost comparisons, or treat the current accuracy–runtime benchmark as sufficient for this contract?
2.  **Exotic payoff extension:** Would an Asian option under Heston be a suitable next test of ML surrogate value against a Monte Carlo reference, or would another exotic payoff provide a more relevant benchmark?
3.  **American pricing and calibration:** Should we first estimate contract-specific early exercise adjustments with CRR before European Heston calibration, or prioritize a direct American Heston pricer (e.g., LSM or PDE)? What quote/maturity and dividend-treatment requirements should guide initial calibration?

**Research status:** W13–W14 constitute a progress update, not a project closeout. The research continues through January 2027.

**Reproducibility note:** W13 quadrature results were independently recomputed on validation/test/stress sets; HGB MAEs were recomputed from stored W12 predictions, not from independently loaded estimators. All 14 CRR convergence rows and 168 sensitivity scenarios were independently reproduced. Hardware-specific runtime and the raw market snapshot have not been independently reproduced.

**Source notebooks and data:**

- [W13 ML–Fourier Benchmark](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W13_ML_Fourier_Benchmark.ipynb)
- [W14 American Option Pricing](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W14_American_Option_Pricing.ipynb)
- [Processed data directory](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/02_Data/processed)
