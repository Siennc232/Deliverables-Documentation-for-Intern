# W09–W10 — Combined Research Progress Report

**Project:** Advanced Chooser Option Pricing with Real-World Data & Machine Learning\
**Underlying:** JPM \| **Dataset:** W06 Synthetic Heston Chooser Prices\
**Research update:** November 17, 2026 (mentor-feedback revision)\
**Scope:** Label audit, control-variate efficiency, and numerical convergence

## 1. Executive Summary

- **W09:** All 10 data-consistency checks passed for 1,000 synthetic labels. Monte Carlo (MC) standard errors varied across splits; the fixed-coefficient BSM control variate improved precision in **9 of 16 selected diagnostic cases**.
- **W10:** Independent path tests confirmed decreasing sampling error with more paths. A small time-step effect was reproduced for **Case 626**; the initial larger effect for **Case 906 was not independently confirmed**.
- **Mentor follow-up:** No universal accuracy threshold; as a practical example, for a **1% ML relative-error target**, aim for synthetic-label error around **0.05%–0.10%**. Tyler endorsed **Fourier-based independent Heston pricing validation** and suggested treating CV-coefficient optimization as later work.
- **Next priority:** Benchmark existing labels independently and quantify errors before selectively repricing or proceeding to market calibration.

## 2. W09 — Synthetic Label Audit

**Sample:** 600 train, 150 validation, 150 test and 100 stress scenarios. All 10 consistency checks passed.

| Split      |   n | Median MC SE | Median relative SE | Feller failure |
|:-----------|----:|-------------:|-------------------:|---------------:|
| Train      | 600 |      0.20964 |             0.544% |         20.67% |
| Validation | 150 |      0.09953 |             0.252% |         20.67% |
| Test       | 150 |      0.10164 |             0.263% |         20.00% |
| Stress     | 100 |      0.15970 |             0.265% |         73.00% |

*MC SE values in USD/share. Training uses 4,096 paths per case; other splits use 16,384.*

**Precision context:** The split median **relative MC SE** ranges from **0.252% to 0.544%**, above Tyler’s illustrative **0.05%–0.10% label-error goal** for a hypothetical 1% ML error target. MC SE is a sampling-uncertainty estimate, **not the observed pricing error**; discretization and benchmark error remain to be assessed.

![W09 MC label uncertainty by split](figures/W09_MC_SE_by_Split.png)

**Control-variate audit:** Reproduced 16 selected cases with maximum absolute price difference **1.58 × 10⁻¹² USD/share**. The fixed-β = 1 BSM control variate lowered SE in **9/16 cases** (median VRF **1.55×**). Case 626: **VRF 162.57×**; Case 270: **VRF 0.52×**. These selected cases are not representative of the whole dataset.

![W09 BSM control variate effectiveness in 16 selected cases](figures/W09_CV_VRF_Selected.png)

## 3. W10 — Path and Time-Step Convergence

**Independent path tests:** For Cases 270, 626, 896 and 906, increased paths from **4,096 → 16,384 → 65,536**, keeping **252 time steps**. MC SE approximately halved whenever the number of paths quadrupled. All 12 comparisons with the original labels had absolute combined z-scores below 1.96.

![W10 independent path convergence](figures/W10_Path_Convergence_Selected.png)

**Time-step tests:** Common random numbers (CRN) coupled the **252, 504 and 1,008-step** simulations on the same Brownian paths. Initial 252-to-1,008-step contrasts:

| Case | Price change | Paired SE | Paired z |
|:-----|-------------:|----------:|---------:|
| 270  |     +0.00320 |   0.05023 |    +0.06 |
| 626  |     +0.00657 |   0.00268 |    +2.45 |
| 896  |     +0.00069 |   0.01374 |    +0.05 |
| 906  |     −0.14171 |   0.04804 |    −2.95 |

*Price changes and SE are in USD/share. Positive means the 1,008-step estimate is higher.*

## 4. Independent Confirmation

Cases 626 and 906 were independently repeated **three times**, using **16,384 paths** per run and paired 252-versus-1,008-step comparisons.

| Case    |   Mean ΔPrice |  Combined SE | Approx. 95% CI             |         z |
|:--------|--------------:|-------------:|:---------------------------|----------:|
| **626** | **+0.003735** | **0.001099** | **[+0.001581, +0.005888]** | **+3.40** |
| **906** | **−0.018390** | **0.019383** | **[−0.056381, +0.019601]** | **−0.95** |

*All price changes, SEs and confidence intervals in USD/share.*

![W10 independent time-step confirmation with 95 percent confidence intervals](figures/W10_Independent_Confirmation_CI.png)

**Finding:** Case 626 has a **detectable but economically small** difference (approximately **0.0084%** of its original price). Case 906's initially large effect **was not confirmed** by independent repeats.

## 5. Limitations

- MC SE measures **sampling error**, not Euler **discretization bias**. Time-step contrasts do not establish the distance from an exact Heston price.
- The fixed-β BSM control variate is not uniformly effective. Feller failure alone does not prove numerical inaccuracy.
- All prices remain **synthetic and frictionless**; no market calibration or ML retraining occurred in W09–W10.

## 6. Mentor Feedback & Research Decisions

**Research communication:** After W09 revealed uneven CV efficiency and W10 showed a small confirmed time-step effect (Case 626), I asked Tyler how to define label accuracy and whether an independent pricing method was needed.

**Tyler’s feedback — November 17, 2026:**

1.  **Accuracy:** There is **no universal absolute or relative tolerance**. As a rule of thumb, synthetic-label error should be at least **one order of magnitude below the desired ML prediction error**; if the ML target is **1%**, a practical label-error goal is **0.05%–0.10%**. Current precision merits improvement to avoid learning MC noise.
2.  **Independent benchmark:** **Necessary.** Use a **Heston Fourier-transform method or a variation** to cross-check Full-Truncation Euler prices.
3.  **Control variate:** The limitations of fixing **β = 1** are expected. A pilot-estimated coefficient may be optimized later, but is **not the immediate priority**.

**Research decision:** Prioritize **Fourier-based independent label validation**; measure relative pricing discrepancies alongside MC SE and time-step sensitivity; identify labels requiring more precise repricing. **Defer broad ML tuning and market calibration** until the audit establishes acceptable label quality. No Fourier benchmark or revised labels are claimed as completed here.

**Next:** W11 Fourier benchmark → label accuracy assessment / targeted repricing → JPM vanilla-option market calibration (subject to option-style and dividend treatment).
