# W19 — Research Progress Report

**Project:** Advanced Chooser Option Pricing Model with Real-World Data & Machine Learning  
**Report date:** December 23, 2026  
**Scope:** Historical accuracy audit, FDM reference refinement, American pricing-route validation, and Asian ML feasibility  
**Status:** Research experiments completed; consolidation and engineering optimization next.

## 1. Executive Summary

- **Historical accuracy:** Standardized pricing evaluation using premium-relative error, reference quality, and latency. Vectorized Lewis remains the preferred Chooser pricing method; the historical single-request P95 was **0.229 ms**.
- **FDM reliability:** Reproduced 10/10 targeted historical prices and established screened references for all 10 cases. Refined FDM resolved six unstable put references and two intrinsic-value discrepancies. All 18 historical fast-route calls were confirmed against Fourier pricing.
- **American routing:** On 24 independent contracts, all four policies achieved **24/24 within 5 bps** against screened references. The original W18 policy achieved the highest observed joint accuracy–latency pass rate (**25%**); the new conservative policy achieved **12.5%** and selected no positive-premium hybrid cases.
- **Asian ML:** HGB achieved **48–64× median pricing speedup** over Adaptive MC, but test and stress MAEs were **$0.8599 and $2.7808/share**, respectively. Retain Adaptive MC as the current Asian pricing method.

## 2. W19_01 — Historical Accuracy and Engineering Audit

**Method:** Recomputed historical errors using `10,000 × |price − reference| / |reference|`, with 1/5/10/20 bps thresholds. The primary comparison uses 5 bps of option premium and a 100 ms latency target. Bid–ask-relative accuracy requires matched market quotes.

| Historical method | Accuracy finding | P95 latency (ms) |
|:---|:---|---:|
| Vectorized Lewis | W13 test MAE $0.000084/share | 0.229 |
| Fourier-trained HGB | 2/150 test cases within 5 bps | 2.649 |
| Asian Adaptive MC (production) | 0/15 within 5 bps sampling half-width | 484.27 |
| W18 American fast route | 16/18 within 5 bps of original FDM references | 17.76 |
| W18 American FDM fallback | Reference reliability assessed separately | 3,947.14 |

The audit reproduced 19 historical input files and passed 12 centralized tests. Only 36/216 W18 references met the quarter-budget numerical screen at a 5 bps target. Historical latency figures use their original measurement protocols.

![Historical Chooser pricing accuracy](figures/W19_01_Chooser_Accuracy.png)

**Research decision:** Prioritize numerical reference quality and pricing-engine efficiency over further Chooser ML tuning. Separate observed pricing error, reference uncertainty, and latency in the common evaluation framework.

## 3. W19_02 — FDM Reference Reliability

**Method:** Replayed 10 targeted contracts; varied time, stock and variance grids independently, then jointly refined the grids. The empirical reference screen allocates 1.25 bps to numerical diagnostics for the 5 bps pricing target.

| Reference refinement | Result |
|:---|:---|
| Historical reproduction | 10/10 within $10^{-8}$/share |
| Six unstable puts | Five passed at 800 × 800 × 400; Case 134 required 1,000 × 1,000 × 500 |
| W18 FDM vs. refined put references | 6/6 within 5 bps |
| W18 unfiltered hybrid vs. refined put references | 1/6 within 5 bps |
| Intrinsic-value discrepancies | Both resolved within $10^{-6}$/share at 600 × 600 × 300 |
| Refined put runtime | 27.21–54.60 s for the six extended cases |

![Refined put reference comparison](figures/W19_02_Put_Reference_Comparison.png)

### Zero-dividend American calls

For non-dividend-paying calls with nonnegative rates, early exercise has no additional value under the modeled assumptions. Compared all 18 W18 fast-route calls against Lewis Fourier, P1/P2 inversion and analytical Heston pricing.

| Comparison | Result |
|:---|:---|
| W18 fast-route price vs. Lewis | 18/18 within 5 bps |
| W18 FDM vs. Lewis | 16/18 within 5 bps |
| FDM deviation — Cases 73 / 74 | 15.35 / 18.48 bps |
| Maximum P1/P2–Lewis difference | 0.0282 bps |

![Zero-dividend call reference audit](figures/W19_02_Zero_Dividend_Call_Audit.png)

**Research decision:** Use the European Heston route directly for eligible zero-dividend calls. Reserve fine-grid FDM for offline references; retain the 10 targeted contracts as numerical regression cases. All 10 final references passed the empirical screen, which is a convergence diagnostic rather than a rigorous error bound.

## 4. W19_03 — American Pricing-Route Validation

**Method:** Compared four frozen policies using a common 5 bps accuracy target and 100 ms latency target. Replaced unreliable historical references where possible, then evaluated 24 independently generated contracts. All independent references passed the numerical screen. The online FDM fallback uses a 200 × 200 × 100 grid.

### Independent benchmark (24 contracts)

| Policy | Exact / Hybrid / FDM | Mean abs. error (bps) | P95 latency (ms) | 5 bps pass | Joint pass |
|:---|:---:|---:|---:|---:|---:|
| All FDM | 0 / 0 / 24 | 1.784 | 482.95 | 100% | 0% |
| W18 Original | 0 / 6 / 18 | 1.499 | 463.18 | 100% | 25.0% |
| Exact + FDM | 3 / 0 / 21 | 1.618 | 459.21 | 100% | 12.5% |
| W19 New | 3 / 0 / 21 | 1.618 | 462.26 | 100% | 12.5% |

![American pricing policy comparison](figures/W19_03_Policy_Comparison.png)

![American pricing latency comparison](figures/W19_03_Latency_Comparison.png)

On the 48 historical held-out contracts, 24 references met the updated verification criteria. W18 Original, Exact + FDM and W19 New each achieved 20/24 accuracy passes among verified cases and 18/48 joint passes across all requests. All FDM achieved 17/24 accuracy passes and no joint passes.

The W19 threshold search disabled the positive-premium hybrid route (threshold −1). Consequently, the new policy made the same routing decisions as Exact + FDM. The original W18 policy retained six fast selections on the independent set, with no observed 5 bps failures.

**Research decision:** Retain the exact-call rule and FDM fallback as the transparent baseline. Keep W18 Hybrid as a candidate for further validation rather than adopt the more conservative W19 threshold. FDM latency remains the principal bottleneck; none of the policies achieved a 100 ms overall P95.

## 5. W19_04 — Asian ML Minimal Benchmark

**Method:** Generated 96 training, 24 test and 12 stress contracts using separate parameter families. Compared a fixed HGB model with Adaptive MC for 12-fixing European arithmetic Asian calls under Heston. Test and stress reference labels used 65,536 antithetic pairs and 504 time steps.

| Metric | Test MC | Test HGB | Stress MC | Stress HGB |
|:---|---:|---:|---:|---:|
| MAE ($/share) | 0.0467 | 0.8599 | 0.0539 | 2.7808 |
| RMSE ($/share) | 0.0670 | 1.0469 | 0.0693 | 2.9773 |
| P95 error (bps) | 80.82 | 1,657.73 | 42.93 | 17,078.89 |
| P50 latency (ms) | 473.38 | 7.36 | 441.05 | 9.13 |
| P95 latency (ms) | 1,173.67 | 16.47 | 1,121.93 | 17.80 |
| Observed 5 bps pass | 25.0% | 4.17% | 25.0% | 0% |
| Within 100 ms | 0% | 100% | 0% | 100% |

![Asian ML pricing accuracy](figures/W19_04_Asian_ML_Accuracy.png)

![Asian ML pricing latency](figures/W19_04_Asian_ML_Latency.png)

HGB was 64.35× faster on test and 48.32× faster on stress at median latency, but its MAE was 18.43× and 51.60× higher than Adaptive MC. Reference sampling half-widths had medians of 47.37 bps (test) and 42.17 bps (stress); the reported 5 bps passes measure agreement with MC point estimates, not confirmed 5 bps accuracy.

**Research decision:** Retain Adaptive MC and archive the current HGB model as a feasibility experiment. Further Asian surrogate development is not a priority for the current delivery.

## 6. W20 — Research Consolidation and Engineering Plan

| Workstream | Next action |
|:---|:---|
| Research consolidation | Organize experiments by research question; retain original W01–W19 history |
| Shared pricing engine | Extract reusable BSM, Fourier, MC, CRR, BAW and FDM functions; remove dynamic notebook imports |
| Evaluation | Centralize reference diagnostics, accuracy metrics, routing results and latency measurement |
| Reproducibility | Provide fixed inputs, experiment configurations, seeds, environment versions and replay/recompute entry points |
| Performance | Measure full request latency and optimize the American FDM bottleneck |
| Deployment and security | Provide independent setup instructions, resource limits, credential management and appropriate data protection |

The final workflow will preserve the experiments that determine model selection, consolidate repeated validations into shared tests, and separate research history from the default execution path.

## 7. Deliverables

| Notebook | Results |
|:---|:---|
| `W19_01_Historical_Accuracy_Audit.ipynb` | Historical accuracy, latency and reference-quality audit |
| `W19_02_FDM_Reliability_Audit.ipynb` | Refined FDM and Fourier references, convergence and bounds diagnostics |
| `W19_03_Hybrid_Routing_Validation.ipynb` | Frozen policies, historical and independent benchmarks |
| `W19_04_Asian_ML_Minimal_Benchmark.ipynb` | MC labels, paired benchmark and summary |

Source: [Project repository](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/main/Chooser_Option_Research). All prices are USD per underlying share; pricing experiments use synthetic model values unless otherwise specified.
