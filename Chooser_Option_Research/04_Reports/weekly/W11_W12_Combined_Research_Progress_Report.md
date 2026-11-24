# W11–W12 — Combined Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM historical reference; **target:** synthetic European Simple Chooser under Heston\
**Research period:** November 17–21, 2026 \| **Report updated:** November 22, 2026\
**Scope:** Independent Fourier pricing, label accuracy, controlled ML comparison, and Lewis cross-validation

## 1. Executive Summary

- **W11 — Independent pricing:** Implemented a Fourier-based Heston Simple Chooser pricer and evaluated all **1,000** W06 synthetic Monte Carlo (MC) labels. The MC–Fourier standardized discrepancies were consistent with sampling variability in aggregate (**mean z = −0.00252; SD = 0.99665**).
- **Numerical precision:** **0/1,000** original labels met our *provisional* **0.1% relative 95% MC sampling half-width** threshold; this is a sampling-precision screen, **not** a finding that all actual label errors exceed 0.1%.
- **W12 — Cross-validation:** Lewis and W11 P1/P2 Fourier inversions agreed across **1,000/1,000** scenarios; maximum relative difference **0.00000651%**.
- **ML reassessment:** Replacing MC training targets with Fourier prices, holding the selected HGB architecture and split fixed, reduced test MAE from **1.02538 to 0.98539 USD/share** (**3.90%** point estimate). The **95% paired-bootstrap interval includes zero**, so the gain is not statistically established.
- **Research continues:** These results complete the current numerical-validation work, **not the overall research appointment**. Real JPM Heston calibration, ML/Fourier runtime benchmarking, and hedging-grade Greeks remain open.

## 2. W11 — Fourier-Based Heston Pricing and Label Audit

**Contract consistency:** Preserved W06's frictionless *European Simple Chooser* definition: a Heston call expiring at `T2` plus an adjusted Heston put expiring at the earlier choice date `T1`. The adjusted put uses `S' = S × exp(−q × (T2 − T1))` and `K' = K × exp(−f × (T2 − T1))`, with deterministic forward rate `f`. This is the same theoretical contract, priced by Fourier inversion rather than Euler MC simulation.

**Implementation checks:**

| Numerical check | Observed result |
|:---|---:|
| Fourier benchmark price, W06 baseline | **28.91517455 USD/share** |
| Integration cutoffs 160 vs. 240, baseline | Stable to displayed precision |
| Near-GBM Fourier / analytical BSM | 29.82909046 / 29.82901784 USD/share |
| Maximum cutoff-160 vs. cutoff-240 change, all 1,000 | **0.000157 USD/share** |

**Full audit against the original W06 MC labels:**

| Split | n | Median observed MC–Fourier difference | Median 95% MC half-width | Cases meeting provisional threshold |
|:---|---:|---:|---:|---:|
| Train | 600 | 0.3448% | 1.0625% | 0 |
| Validation | 150 | 0.1785% | 0.4937% | 0 |
| Test | 150 | 0.1758% | 0.5162% | 0 |
| Stress | 100 | 0.1747% | 0.5202% | 0 |

![W11 full label audit](figures/W11_Fourier_Label_Audit_by_Split.png)

The standardized difference `z = (MC price − Fourier price) / MC SE` had **median \|z\| = 0.69435**, with **51/1,000 (5.1%)** cases beyond ±1.96. This is broadly compatible with expected MC fluctuations, but **does not prove zero time-discretization bias** or certify each individual label.

**Accuracy criterion:** Tyler suggested approximately **0.05%–0.10% label error** when targeting **1% ML relative error**. Our stricter diagnostic, `1.96 × MC SE / |Fourier price| ≤ 0.1%`, is a **provisional sampling half-width criterion**, not an independently established bound on total pricing error.

## 3. W11 — Reassessment of the Existing ML Surrogate

The original W07 validation-selected **HGB Correction** model was re-evaluated against Fourier rather than noisy MC reference prices. Its test MAE was **1.03205 USD/share against the original MC labels** versus **1.02538 USD/share against Fourier**. The original MC labels themselves differed from Fourier by **0.09019 USD/share** test MAE.

**Controlled training-label experiment:** A cloned HGB model kept **the same features, architecture, hyperparameters, and train/validation/test/stress splits**. Only training labels changed from MC to Fourier prices; model evaluation used the common Fourier reference. No new hyperparameter search was performed.

| Split      | MC-trained MAE | Fourier-trained MAE | Relative MAE improvement |
|:-----------|---------------:|--------------------:|-------------------------:|
| Validation |        0.91760 |         **0.88221** |                    3.86% |
| Test       |        1.02538 |         **0.98539** |                    3.90% |
| Stress     |        1.62941 |         **1.59366** |                    2.19% |

*MAE in USD/share; point estimates only. The test BSM baseline against Fourier was 4.49549 USD/share.*

## 4. W12 — Lewis Fourier Cross-Validation

**Method:** Compared W11's Heston P1/P2 inversion with a Lewis single-integral inversion using the **same Heston characteristic function and Simple Chooser decomposition**.

| Result                                |                    Value |
|:--------------------------------------|-------------------------:|
| Cases cross-checked                   |        **1,000 / 1,000** |
| Maximum absolute Lewis–W11 difference | **0.00000420 USD/share** |
| Maximum relative difference           |          **0.00000651%** |
| Maximum difference location           | Stress subset (case 904) |
| W06/W11 case alignment                |                   Passed |

Agreement across the sampled parameter range supports **cross-formula numerical consistency**. Because both approaches share a characteristic function and modeling assumptions, their small difference is **not a rigorous bound on total Heston pricing error**.

![W12 original Monte Carlo label sampling precision](figures/W12_Original_Label_Precision.png)

## 5. W12 — Reproducibility and Paired-Bootstrap Assessment

The W12 re-run reproduced the original-model and Fourier-trained-model results. A **10,000-resample paired bootstrap**, using the same evaluation cases for both fixed trained models, quantified the uncertainty in their MAE differences.

| Split | MAE gain (USD/share) | Relative gain | Approx. 95% bootstrap CI (USD/share) | Cases improved |
|:---|---:|---:|:---|---:|
| Validation | +0.03539 | 3.86% | [−0.01116, +0.08323] | 58.0% |
| Test | +0.03998 | 3.90% | [−0.01655, +0.09738] | 54.7% |
| Stress | +0.03575 | 2.19% | [−0.04059, +0.10904] | 57.0% |

![W12 paired-bootstrap comparison](figures/W12_Paired_Bootstrap_Comparison.png)

**Interpretation:** All intervals include zero; there is **no statistically established MAE improvement** from Fourier retraining under this fixed-model comparison. Test median relative error slightly increased (**1.57690% → 1.60785%**) even as test MAE and p90 relative error improved. More precise labels are desirable for numerical reliability, but training-label noise has **not been demonstrated to be the dominant source of ML approximation error**.

## 6. Research Limitations, Mentor Connection & Next Priorities

**Established:** Fourier pricing is numerically stable over the tested cutoffs; two inversion representations are closely consistent across the sampled scenarios; the original label MC uncertainty is too wide to certify the provisional sampling target; fixed-architecture retraining shows modest, statistically uncertain MAE gains.

**Not established:** A strict continuous-time Heston price error bound; empirical calibration to JPM market option quotes; a speed/accuracy comparison of **ML vs. Fourier**; or no-arbitrage and hedging-grade ML Greeks. The previously observed negative/bump-sensitive ML Gamma remains a documented limitation; **the current surrogate is not intended for hedging**.

**Mentor feedback implemented:** After receiving the separate W09–W10 report, Tyler recommended Fourier-based independent pricing and a practical label-error goal around 0.05%–0.10% for a 1% ML-error objective, while leaving control-variate coefficient optimization for later. W11–W12 implemented the independent benchmark and examined the effect of label quality on the surrogate.

**Two questions for the next Tyler discussion:**

1.  **ML surrogate purpose:** Since a Fourier method works for this European Simple Chooser, should we next benchmark **ML vs. Fourier runtime at comparable accuracy** to clarify when the surrogate offers practical value?
2.  **External validity:** Should the December–January work prioritize **JPM Heston market calibration**? Standard listed JPM equity options are generally American-style while the current Fourier engine is European-style; exercise and dividend treatment must be agreed before using market quotes for calibration.

**Research status:** W11–W12 are a **progress update**, not a project closeout. The research appointment continues through **January 2027**. No real-market calibration or permanent replacement of the original W06 labels is claimed here.
