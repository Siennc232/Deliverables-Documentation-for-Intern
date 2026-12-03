# W13–W14 — Combined Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM historical reference; synthetic European Simple Chooser under Heston; listed JPM vanilla options\
**Experimental report:** December 1, 2026 (Chicago time)\
**Report updated:** December 2, 2026 — mentor feedback and next-stage research plan added\
**Scope:** Vectorized Fourier pricing, ML accuracy–runtime benchmarking, American option pricing, and preliminary market data screening

## 1. Executive Summary

- **W13 — Numerical efficiency:** Implemented a batched Lewis Fourier pricer using Gauss–Legendre quadrature. With 128 nodes, test MAE was **0.00008395 USD/share**, compared with **0.98539 USD/share** for the Fourier-trained HGB surrogate.
- **W13 — Runtime:** Vectorized Fourier was faster than both HGB models at batch sizes of 1–100. At 10,000 valuations, Fourier-trained HGB was **2.37× faster**, but retained substantially larger approximation error.
- **W14 — American pricing:** Validated a CRR binomial tree against European BSM. At 2,000 steps, European pricing error was **0.00218 USD/share**; the baseline American put early exercise premium was **0.58180 USD/share**.
- **W14 — Sensitivity:** Across **168** scenarios, early exercise premiums varied with dividend yield, moneyness, and option type.
- **Market data:** The notebook recorded **484** JPM option records, including **193** passing an initial bid–ask spread screen. Real-market Heston calibration remains pending.
- **December 2 mentor feedback:** The mentor confirmed that progress was broadly in line with expectations. Recommended limiting further Simple Chooser tree-model tuning to a reasonable convergence level, raising the priority of Asian options, benchmarking the Barone–Adesi and Whaley (BAW) American approximation against CRR, and starting American Heston pricing with the finite difference method (FDM).

## 2. W13 — Vectorized Fourier Implementation and Numerical Validation

**Method:** Preserved the W11–W12 Heston characteristic function and European Simple Chooser decomposition. Replaced scalar adaptive Lewis integration with batched Gauss–Legendre quadrature (upper integration cutoff: 240).

**Experimental controls:** Original 1,000 W06 scenarios; unchanged train/validation/test/stress splits (600/150/150/100); original W07 and W12 HGB models; common W11 P1/P2 Fourier reference. The HGB runtime includes BSM reconstruction and model prediction.

### Quadrature selection — validation set (n = 150)

| Nodes | MAE (USD/share) | Maximum relative error | Meets provisional 0.01% tolerance |
|:---|---:|---:|:--:|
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
|:---|---:|---:|---:|---:|
| P1/P2 Adaptive | ≈ 0 | ≈ 0 | ≈ 0% | ≈ 0 |
| Lewis Adaptive | 0.00000078 | 0.00000084 | 0.00000227% | 0.00000155 |
| **Lewis Vectorized** | **0.00008395** | **0.00008507** | **0.00027485%** | **0.00009490** |
| ML MC-trained | 1.02538 | 1.45225 | 5.75824% | 1.62941 |
| ML Fourier-trained | 0.98539 | 1.40231 | 5.45605% | 1.59366 |

*MAE and RMSE in USD/share against W11 Fourier prices; P1/P2 is a reference-method consistency check. HGB MAEs reproduce W12; its 3.90% point improvement remains statistically unestablished.*

### Runtime comparison

| Batch size | P1/P2 Adaptive (ms) | Lewis Adaptive (ms) | Lewis Vectorized (ms) | ML MC-trained (ms) | ML Fourier-trained (ms) |
|---:|---:|---:|---:|---:|---:|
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
|---:|---:|---:|---:|---:|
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
|:---|---:|
| Snapshot date (Chicago time) | December 1, 2026 |
| Available expiration dates | 15 |
| Expirations collected | 6 (Dec. 4, 2026–Jan. 8, 2027) |
| Option records retrieved | **484** |
| Valid bid–ask records | **287 (59.3%)** |
| Passed initial relative spread ≤ 20% screen | **193 (39.9% of all records)** |

**Screen:** Positive bid, ask ≥ bid, finite relative spread; mid = (bid + ask)/2; provisional spread threshold = 20% of mid.

- Extend maturity coverage beyond the first six short-dated expirations.
- Capture contemporaneous spot, risk-free term structure, dividend schedule, and quote timing; retrieval time is not a verified quote timestamp.
- The counts are recorded in the notebook output. The 484-row raw snapshot is preserved at [`W14_JPM_Option_Chain_20261202T032634Z.csv`](../../02_Data/processed/W14_JPM_Option_Chain_20261202T032634Z.csv); retrieval time is not a verified quote timestamp, so contemporaneous inputs and quote timing must still be checked before calibration.
- **No real-market calibration has been performed.**

## 7. Research Limitations, Mentor Connection & Next Priorities

**Mentor feedback implemented:** Following the November 23 discussion, compared ML with an optimized conventional pricer and established an American/European pricing benchmark as preparation for market calibration.

**Established:** Held-out Fourier numerical consistency; batch-dependent runtime trade-off; CRR convergence; early exercise sensitivity; preliminary JPM quote collection.

**Not established:** Comparable-accuracy ML speed advantage; training/label-generation and memory costs; amortized break-even point; American Heston pricing; validated American-to-European quote adjustment; market-calibrated parameters; hedging-grade Greeks.

### December 2, 2026 — Mentor discussion and feedback

**Overall assessment:** The mentor confirmed that the week's research progress was broadly in line with expectations. The following records the three questions raised, the mentor's guidance (English paraphrase of the original Chinese feedback), and the proposed implementation response. Proposed tasks are not completed experiments.

#### Q1. Simple Chooser — Comparable-accuracy computational efficiency

**Research question:** Should we continue improving the existing HGB surrogate toward Fourier-level accuracy before completing the computational-efficiency comparison?

**Mentor feedback:** Do not pursue the extreme numerical precision of Fourier with the current tree-based ML model. Tree models have difficulty approximating smooth option-price surfaces at very high precision; aggressive tuning is unlikely to justify the additional effort. A reasonably converged model is sufficient for the current purpose.

**Research response:**

- Retain the existing HGB models, W13 accuracy–runtime benchmark and 128-node vectorized Lewis reference; avoid extensive additional hyperparameter tuning.
- Treat the observed small-batch Fourier advantage and large-batch ML throughput advantage as contract- and implementation-specific findings, not a general superiority claim.
- If a further convergence check is needed, use a bounded validation-only experiment and document the stopping criterion; no new numerical convergence threshold was prescribed by the mentor.
- Record training cost, memory and amortized break-even as open items; prioritize them only when relevant to a subsequent application.

**Decision:** Reduce the priority of further Simple Chooser surrogate optimization. Preserve the benchmark as a reference for subsequent exotic-payoff research. The feedback does not establish that the HGB model meets the earlier 1% error objective or that the same-accuracy comparison has been completed.

#### Q2. Exotic payoff extension — Asian options under Heston

**Research question:** Would Asian options under Heston be a suitable next test of the practical value of ML surrogates against Monte Carlo pricing?

**Mentor feedback:** Strongly supported this direction and recommended raising its priority.

**Proposed implementation:**

- Start with a European-style arithmetic-average Asian option under Heston; specify the averaging schedule, payoff and dividend assumptions explicitly.
- Reuse the Heston path simulation, antithetic sampling and numerical-validation workflow developed in W06–W12; investigate variance reduction appropriate to the new payoff.
- Validate path discretization and sampling uncertainty before using simulated prices as supervised-learning labels.
- Compare a new surrogate against a properly implemented Monte Carlo benchmark using held-out accuracy, runtime, throughput and resource costs; account for label-generation and training costs separately.

**Research objective:** Test whether the computational value of ML increases when the payoff is path-dependent and the existing Simple Chooser Fourier decomposition is no longer applicable. Any speed or accuracy improvement remains a hypothesis until tested.

#### Q3. Market calibration — American-to-European adjustment and American Heston pricing

The mentor identified two complementary technical directions rather than requiring an immediate choice between them.

**Q3(a) — Barone–Adesi and Whaley (BAW) approximation versus CRR**

**Mentor feedback:** Use the existing CRR model to compare American option prices obtained from the BAW approximation with CRR benchmark prices. Examine their differences as an entry point to understanding and estimating the early exercise premium.

**Proposed implementation:**

- Implement BAW for American calls and puts under matched constant-volatility and continuous-dividend assumptions.

- Use convergence-tested CRR prices as a numerical benchmark; CRR is not an exact or market-observed American price.

- Begin with the W14 baseline and 168-case dividend-yield/moneyness grid; extend volatility, maturity and interest-rate coverage as needed.

- Compare both total American price error and early exercise premium error. With a common European BSM reference, define:

  `EEP_BAW = American_BAW − European_BSM`

  `EEP_CRR = American_CRR − European_CRR` (same CRR time grid)

  `Price error = American_BAW − American_CRR`

  `Premium error = EEP_BAW − EEP_CRR`

  Check European CRR convergence to BSM so that discretization differences are not misinterpreted as approximation error.

- Report signed error, MAE, maximum absolute error and sensitivity by option type and parameter regime. Relative premium errors should be interpreted cautiously when the benchmark premium is near zero.

- Assess the feasibility of the candidate conversion `European-equivalent quote ≈ American market quote − estimated EEP`. Its reliability depends on the exercise-premium estimate and consistent contract, volatility and dividend inputs; it has not yet been validated for JPM quotes or Heston calibration.

**Research objective:** Determine where a computationally inexpensive American approximation is sufficiently reliable for a preliminary price adjustment, and identify parameter regions where it may distort calibration. This experiment is a constant-volatility benchmark, not a validation of the true Heston early exercise premium.

**Q3(b) — Finite difference method (FDM) for American Heston pricing**

**Mentor feedback:** Recommended starting with the finite difference method for Heston American option pricing.

**Proposed implementation:**

- Learn and implement a one-dimensional Black–Scholes finite difference pricer, validating European prices against analytical BSM and American prices against convergence-tested CRR.
- Study the early exercise constraint (option value must not fall below intrinsic value), boundary conditions, grid/time-step convergence and numerical stability.
- Extend to the two-dimensional Heston pricing problem in stock price and variance, including the mixed derivative arising from correlated shocks and the American exercise constraint.
- Validate the European Heston FDM implementation against the existing Fourier vanilla pricer before introducing American exercise; check the constant-volatility limit and relevant financial bounds.
- Only after numerical validation, examine the feasibility of a direct American Heston calibration objective with market quotes and an appropriate dividend treatment.

**Research objective:** Build a numerically validated American pricer consistent with the stochastic-volatility and exercise assumptions used in calibration. The specific FDM discretization, solver, grid and calibration loss remain to be determined; the mentor recommended FDM, not a particular numerical scheme.

### Revised next-stage priorities — proposed by the researcher

| Priority | Workstream | Next deliverable / verification |
|:---|:---|:---|
| High | Heston Asian option | Define payoff and implement a validated Monte Carlo benchmark; audit label precision before ML training |
| High | BAW vs. CRR | Quantify American price and early exercise premium approximation errors across the W14 grid |
| Parallel, staged | American Heston FDM | 1D Black–Scholes FDM validation, followed by 2D Heston and early exercise treatment |
| Deferred / conditional | Simple Chooser ML tuning | Retain current benchmark; additional convergence checks only if justified |
| Dependent on validation | JPM market calibration | Recover and verify raw quotes, broaden maturity coverage, synchronize market inputs, validate exercise/dividend treatment |

**Provisional sequence:** W15–W16 prioritize the Asian Monte Carlo baseline and BAW–CRR comparison, with FDM theory and 1D implementation in parallel as time allows. Subsequent weeks advance Asian surrogate experiments and 2D American Heston FDM subject to numerical verification. The sequence is a proposed implementation plan, not a mentor-prescribed weekly schedule.

**Current boundary:** No Asian option pricing results, BAW errors, FDM prices, American Heston calibration or European-equivalent JPM market prices have been obtained as part of W13–W14. These are new research tasks arising from the December 2 feedback.

**Research status:** W13–W14 constitute a progress update, not a project closeout. The research continues through January 2027.

**Reproducibility note:** W13 quadrature results were independently recomputed on validation/test/stress sets; HGB MAEs were recomputed from stored W12 predictions, not from independently loaded estimators. All 14 CRR convergence rows and 168 sensitivity scenarios were independently reproduced. Hardware-specific runtime and the raw market snapshot have not been independently reproduced.

**Source notebooks and data:**

- [W13 ML–Fourier Benchmark](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W13_ML_Fourier_Benchmark.ipynb)
- [W14 American Option Pricing](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/main/Chooser_Option_Research/03_Code/W14_American_Option_Pricing.ipynb)
- [Processed data directory](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research/02_Data/processed)
