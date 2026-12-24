# Chooser Option Research

Advanced Chooser Option Pricing Model with Real-World Data & Machine Learning.

The project starts with a BSM pricing benchmark, then plans Heston Monte Carlo simulation, ML volatility forecasting and direct model-price prediction. Initial market data covers JPM, VIX and Treasury yields for 2018–2024.

## Week 1 deliverables

| Deliverable | File |
| --- | --- |
| Weekly research report | [W01_Weekly_Report.md](04_Reports/weekly/W01_Weekly_Report.md) |
| Data requirement specification | [W01_Data_Requirement_Specification.md](04_Reports/weekly/W01_Data_Requirement_Specification.md) |
| API connection tests and preliminary validation | [W01_API_Connection_Test.ipynb](03_Code/W01_API_Connection_Test.ipynb) |
| Reusable data retrieval functions | [W01_data_extraction.py](03_Code/src/W01_data_extraction.py) |
| Cross-source findings | [W01_Cross_Source_Validation.md](06_Research_Notes/W01_Cross_Source_Validation.md) |
| Initial raw datasets | [02_Data/raw](02_Data/raw/) |
| Reference documents | [01_References](01_References/) |

## Week 2 deliverables

| Deliverable | File |
|----|----|
| Preprocessing and feature-engineering notebook | [W02_Data_Preprocessing.ipynb](03_Code/W02_Data_Preprocessing.ipynb) |
| Aligned market dataset | [W02_Aligned_Market_Data.csv](02_Data/processed/W02_Aligned_Market_Data.csv) |
| Complete feature dataset | [W02_Feature_Dataset.csv](02_Data/processed/W02_Feature_Dataset.csv) |
| Weekly research report | [W02_Weekly_Report.md](04_Reports/weekly/W02_Weekly_Report.md) |

## Week 3 deliverables

| Deliverable | File |
|----|----|
| BSM chooser option pricing and sensitivity notebook | [W03_BSM_Chooser_Option_Pricing.ipynb](03_Code/W03_BSM_Chooser_Option_Pricing.ipynb) |
| Chooser sensitivity analysis chart | [W03_Chooser_Sensitivity.png](04_Reports/weekly/figures/W03_Chooser_Sensitivity.png) |
| Weekly research report | [W03_Weekly_Report.md](04_Reports/weekly/W03_Weekly_Report.md) |

## Weeks 4–5 deliverables

| Deliverable | File |
|----|----|
| Heston Monte Carlo notebook | [W04_Heston_Monte_Carlo.ipynb](03_Code/W04_Heston_Monte_Carlo.ipynb) |
| ML volatility research notebook | [W05_ML_Research_Design.ipynb](03_Code/W05_ML_Research_Design.ipynb) |
| Combined W04–W05 research report (Markdown) | [W04_W05_Combined_Research_Report.md](04_Reports/weekly/W04_W05_Combined_Research_Report.md) |
| Combined W04–W05 research report (HTML) | [W04_W05_Combined_Research_Report.html](04_Reports/weekly/W04_W05_Combined_Research_Report.html) |
| Combined W04–W05 research report (PDF) | [W04_W05_Combined_Research_Report.pdf](04_Reports/weekly/W04_W05_Combined_Research_Report.pdf) |

## Weeks 6–8 deliverables

| Deliverable | File |
|----|----|
| Synthetic Heston pricing notebook | [W06_Synthetic_Heston_Pricing.ipynb](03_Code/W06_Synthetic_Heston_Pricing.ipynb) |
| Synthetic Heston pricing dataset | [W06_Synthetic_Heston_Dataset.csv](02_Data/processed/W06_Synthetic_Heston_Dataset.csv) |
| Direct Heston pricing ML notebook | [W07_Heston_Direct_Pricing_ML.ipynb](03_Code/W07_Heston_Direct_Pricing_ML.ipynb) |
| W07 model comparison metrics | [W07_Model_Comparison.csv](02_Data/processed/W07_Model_Comparison.csv) |
| W07 test-error diagnostics against Monte Carlo uncertainty | [W07_Test_Error_Diagnostics.csv](02_Data/processed/W07_Test_Error_Diagnostics.csv) |
| Selected W07 pricing model used by W08 | [W07_Selected_Pricing_Model.joblib](03_Code/models/W07_Selected_Pricing_Model.joblib) |
| W07 predicted-versus-Heston chart | [W07_Predicted_vs_Heston.png](04_Reports/weekly/figures/W07_Predicted_vs_Heston.png) |
| W08 pricing robustness and Greeks analysis notebook | [W08_Heston_Pricing_Robustness.ipynb](03_Code/W08_Heston_Pricing_Robustness.ipynb) |
| W08 feature-importance chart | [W08_Heston_Feature_Importance.png](04_Reports/weekly/figures/W08_Heston_Feature_Importance.png) |
| W08 moneyness robustness chart | [W08_Pricing_Robustness_Moneyness.png](04_Reports/weekly/figures/W08_Pricing_Robustness_Moneyness.png) |
| Combined W06–W08 research report (Markdown) | [W06-W08_Research_Report.md](04_Reports/weekly/W06-W08_Research_Report.md) |
| Combined W06–W08 research report (HTML) | [W06-W08_Research_Report.html](04_Reports/weekly/W06-W08_Research_Report.html) |
| Combined W06–W08 research report (PDF) | [W06-W08_Research_Report.pdf](04_Reports/weekly/W06-W08_Research_Report.pdf) |

## Weeks 9–12 deliverables

| Deliverable | File |
|----|----|
| W09–W10 label audit and convergence notebook | [W09_10_Heston_Label_Audit.ipynb](03_Code/W09_10_Heston_Label_Audit.ipynb) |
| W09–W10 research report (Markdown) | [W09_W10_Combined_Research_Progress_Report.md](04_Reports/weekly/W09_W10_Combined_Research_Progress_Report.md) |
| W09–W10 research report (HTML/PDF) | [HTML](04_Reports/weekly/W09_W10_Combined_Research_Progress_Report.html) / [PDF](04_Reports/weekly/W09_W10_Combined_Research_Progress_Report.pdf) |
| W11 Fourier benchmark notebook | [W11_Heston_Fourier_Benchmark.ipynb](03_Code/W11_Heston_Fourier_Benchmark.ipynb) |
| W12 final validation notebook | [W12_Final_Validation.ipynb](03_Code/W12_Final_Validation.ipynb) |
| W11–W12 research report (Markdown) | [W11_W12_Combined_Research_Progress_Report.md](04_Reports/weekly/W11_W12_Combined_Research_Progress_Report.md) |
| W11–W12 research report (HTML/PDF) | [HTML](04_Reports/weekly/W11_W12_Combined_Research_Progress_Report.html) / [PDF](04_Reports/weekly/W11_W12_Combined_Research_Progress_Report.pdf) |
| W09–W12 annotated study guide and mentor log | [W09_W12_Annotated_Study_Guide_and_Mentor_Log.md](06_Research_Notes/study%20guide/W09_W12_Annotated_Study_Guide_and_Mentor_Log.md) |

Processed artifacts include W09 label-audit candidates, W10 convergence summaries, W11 Fourier audits and validation, and W12 cross-validation, predictions, model comparisons, bootstrap summaries, and final metrics under [`02_Data/processed`](02_Data/processed/). The W12 Fourier-trained comparison model is [W12_Fourier_Comparison_Model.joblib](03_Code/models/W12_Fourier_Comparison_Model.joblib). The reports include the corresponding W09–W12 figures.

## Weeks 13–14 deliverables

| Deliverable | File |
|----|----|
| W13 ML/Fourier accuracy and runtime benchmark | [W13_ML_Fourier_Benchmark.ipynb](03_Code/W13_ML_Fourier_Benchmark.ipynb) |
| W14 American-option pricing and CRR analysis | [W14_American_Option_Pricing.ipynb](03_Code/W14_American_Option_Pricing.ipynb) |
| W13 accuracy, quadrature, and runtime outputs | [`02_Data/processed`](02_Data/processed/) (`W13_*.csv`) |
| W14 CRR convergence and early-exercise outputs | [W14_CRR_Convergence.csv](02_Data/processed/W14_CRR_Convergence.csv), [W14_Early_Exercise_Premium.csv](02_Data/processed/W14_Early_Exercise_Premium.csv) |
| W13/W14 benchmark figures | [`04_Reports/weekly/figures`](04_Reports/weekly/figures/) |
| W13–W14 combined progress report (Markdown) | [W13_W14_Combined_Research_Progress_Report.md](04_Reports/weekly/W13_W14_Combined_Research_Progress_Report.md) |
| W13–W14 combined progress report (Dec. 2 update with mentor feedback and next-stage plan) | [W13_W14_Combined_Research_Progress_Report_Updated_2026-12-02.md](04_Reports/weekly/W13_W14_Combined_Research_Progress_Report_Updated_2026-12-02.md) |
| W13–W14 combined progress report (HTML/PDF) | [HTML](04_Reports/weekly/W13_W14_Combined_Research_Progress_Report.html) / [PDF](04_Reports/weekly/W13_W14_Combined_Research_Progress_Report.pdf) |
| W14 JPM option-chain snapshot (retrieved Dec. 1, 2026, Chicago time) | [W14_JPM_Option_Chain_20261202T032634Z.csv](02_Data/processed/W14_JPM_Option_Chain_20261202T032634Z.csv) |

The option-chain filename uses a UTC timestamp; the CSV's retrieval times correspond to December 1, 2026, Chicago time.

## Weeks 15–16 deliverables

| Deliverable | File |
|----|----|
| W15 Heston Asian-option Monte Carlo notebook | [W15_Heston_Asian_Pricing.ipynb](03_Code/W15_Heston_Asian_Pricing.ipynb) |
| W15 GBM validation, Monte Carlo convergence, and sensitivity outputs | [GBM validation](02_Data/processed/W15_Asian_GBM_Validation.csv), [convergence](02_Data/processed/W15_Asian_MC_Convergence.csv), [sensitivity](02_Data/processed/W15_Asian_Sensitivity.csv) |
| W15 Asian-option benchmark figures | [Path-count convergence](04_Reports/weekly/figures/W15_Asian_Path_Count.png), [time-step convergence](04_Reports/weekly/figures/W15_Asian_Time_Steps.png), [sensitivity](04_Reports/weekly/figures/W15_Asian_Sensitivity.png) |
| W16 Barone–Adesi–Whaley and CRR benchmark notebook | [W16_BAW_CRR_Benchmark.ipynb](03_Code/W16_BAW_CRR_Benchmark.ipynb) |
| W16 168-case benchmark and error summary | [benchmark](02_Data/processed/W16_BAW_CRR_Benchmark.csv), [error summary](02_Data/processed/W16_BAW_CRR_Error_Summary.csv) |
| W16 BAW/CRR premium and error figures | [Call premium](04_Reports/weekly/figures/W16_BAW_CRR_call_Premium.png), [call error](04_Reports/weekly/figures/W16_BAW_CRR_call_Error.png), [put premium](04_Reports/weekly/figures/W16_BAW_CRR_put_Premium.png), [put error](04_Reports/weekly/figures/W16_BAW_CRR_put_Error.png) |
| W15–W16 combined progress report | [Markdown](04_Reports/weekly/W15_W16_Combined_Research_Progress_Report.md), [HTML](04_Reports/weekly/W15_W16_Combined_Research_Progress_Report.html), [PDF](04_Reports/weekly/W15_W16_Combined_Research_Progress_Report.pdf) |
| W17-preparation 1D finite-difference pilot output and figure | [W17_1D_FDM_Pilot.csv](02_Data/processed/W17_1D_FDM_Pilot.csv), [grid-refinement figure](04_Reports/weekly/figures/W17_1D_FDM_Pilot_Convergence.png) |

## Week 17 deliverables

| Deliverable | File |
|----|----|
| W17 adaptive Heston Asian Monte Carlo notebook | [W17_Asian_Adaptive_MC.ipynb](03_Code/W17_Asian_Adaptive_MC.ipynb) |
| W17 adaptive Asian benchmark and summary | [benchmark](02_Data/processed/W17_Asian_Adaptive_MC_Benchmark.csv), [summary](02_Data/processed/W17_Asian_Adaptive_MC_Summary.csv) |
| W17 Asian precision and adaptive-MC figures | [precision/runtime](04_Reports/weekly/figures/W17_Asian_Precision_Runtime.png), [research mode](04_Reports/weekly/figures/W17_Asian_Adaptive_research.png), [production mode](04_Reports/weekly/figures/W17_Asian_Adaptive_production.png) |
| W17 BAW applicability notebook | [W17_BAW_Applicability_Grid.ipynb](03_Code/W17_BAW_Applicability_Grid.ipynb) |
| W17 2,400-case BAW applicability benchmark and summary | [grid](02_Data/processed/W17_BAW_Applicability_Grid.csv), [summary](02_Data/processed/W17_BAW_Applicability_Summary.csv), [checkpoint](02_Data/processed/W17_BAW_Applicability_Checkpoint.csv) |
| W17 BAW threshold and policy-validation outputs | [threshold search](02_Data/processed/W17_BAW_Threshold_Search.csv), [validation](02_Data/processed/W17_BAW_Policy_Validation.csv), [held-out test](02_Data/processed/W17_BAW_Policy_Heldout_Test.csv), [test summary](02_Data/processed/W17_BAW_Policy_Test_Summary.csv) |
| W17 BAW applicability and policy figures | [call applicability](04_Reports/weekly/figures/W17_BAW_call_Applicability.png), [put applicability](04_Reports/weekly/figures/W17_BAW_put_Applicability.png), [decision tree](04_Reports/weekly/figures/W17_BAW_Decision_Tree.png) |
| W17 research progress report | [Markdown](04_Reports/weekly/W17_Research_Progress_Report.md), [HTML](04_Reports/weekly/W17_Research_Progress_Report.html), [PDF](04_Reports/weekly/W17_Research_Progress_Report.pdf) |

## Week 18 deliverables

| Deliverable | File |
|----|----|
| W18 American Heston finite-difference notebook | [W18_American_Heston_FDM.ipynb](03_Code/W18_American_Heston_FDM.ipynb) |
| W18 Heston calibration-comparison notebook | [W18_Heston_Calibration_Comparison.ipynb](03_Code/W18_Heston_Calibration_Comparison.ipynb) |
| W18 Heston FDM convergence and validation outputs | [convergence](02_Data/processed/W18_Heston_FDM_Convergence.csv), [GBM validation](02_Data/processed/W18_Heston_FDM_GBM_Validation.csv), [parameter bounds](02_Data/processed/W18_Heston_FDM_Bounds.csv) |
| W18 American premium, calibration, and parameter-recovery outputs | [synthetic quotes](02_Data/processed/W18_Synthetic_American_Quotes.csv), [adjusted quotes](02_Data/processed/W18_Calibration_Adjusted_Quotes.csv), [pricing evaluation](02_Data/processed/W18_Calibration_Pricing_Evaluation.csv), [error summary](02_Data/processed/W18_Calibration_Error_Summary.csv), [calibration parameters](02_Data/processed/W18_Heston_Calibration_Parameters.csv), [parameter recovery](02_Data/processed/W18_Parameter_Recovery.csv) |
| W18 hybrid-policy benchmark and transfer outputs | [hybrid benchmark](02_Data/processed/W18_Heston_Hybrid_Benchmark.csv), [checkpoint](02_Data/processed/W18_Heston_Hybrid_Checkpoint.csv), [held-out policy](02_Data/processed/W18_Heston_Policy_Heldout.csv), [policy summary](02_Data/processed/W18_Heston_Policy_Summary.csv), [threshold search](02_Data/processed/W18_Heston_Threshold_Search.csv), [runtime summary](02_Data/processed/W18_Hybrid_Runtime_Summary.csv), [W17 transfer summary](02_Data/processed/W18_W17_Policy_Transfer_Summary.csv) |
| W18 benchmark figures | [FDM convergence](04_Reports/weekly/figures/W18_Heston_FDM_Convergence.png), [premium comparison](04_Reports/weekly/figures/W18_Heston_Premium_Comparison.png), [calibration comparison](04_Reports/weekly/figures/W18_Heston_Calibration_Comparison.png), [threshold selection](04_Reports/weekly/figures/W18_Heston_Threshold_Selection.png) |
| W18 research progress report | [Markdown](04_Reports/weekly/W18_Research_Progress_Report.md), [HTML](04_Reports/weekly/W18_Research_Progress_Report.html), [PDF](04_Reports/weekly/W18_Research_Progress_Report.pdf) |

## Week 19 deliverables

| Deliverable | File |
|----|----|
| W19 historical accuracy audit notebook | [W19_01_Historical_Accuracy_Audit.ipynb](03_Code/W19_01_Historical_Accuracy_Audit.ipynb) |
| W19 audit source kit and engineering audit | [audit kit ZIP](03_Code/W19_Audit_Kit.zip), [engineering audit](03_Code/W19_Audit_Kit/W19_Engineering_Audit.md) |
| W19 data inventory | [W19_01_Data_Inventory.csv](02_Data/processed/W19_01/W19_01_Data_Inventory.csv) |
| W19 chooser, American, Asian, and FDM analysis tables | [chooser test](03_Code/W19_01_audit/analysis/W19_01_Chooser_Test.csv), [chooser stress](03_Code/W19_01_audit/analysis/W19_01_Chooser_Stress.csv), [American accuracy](03_Code/W19_01_audit/analysis/W19_01_American_Accuracy.csv), [Asian reliability](03_Code/W19_01_audit/analysis/W19_01_Asian_MC_Reliability.csv), [FDM reference accuracy](03_Code/W19_01_audit/analysis/W19_01_FDM_Reference_Accuracy.csv) |
| W19 audit figures | [Chooser accuracy](04_Reports/weekly/figures/W19_01_Chooser_Accuracy.png), [American accuracy](04_Reports/weekly/figures/W19_01_American_Accuracy.png), [Asian MC reliability](04_Reports/weekly/figures/W19_01_Asian_MC_Reliability.png) |
| W19_02 targeted FDM reliability audit | [notebook](03_Code/W19_02_FDM_Reliability_Audit.ipynb); [contract configuration](02_Data/processed/W19_02/20261223_135515/Contract_Configuration.json), [source hashes](02_Data/processed/W19_02/20261223_135515/Fourier_Source_Hashes.json), [selected hybrid cases](02_Data/processed/W19_02/20261223_135515/Selected_Hybrid_Cases.csv), [baseline reproduction](02_Data/processed/W19_02/20261223_135515/W19_02_Baseline_Reproduction.csv), [grid diagnostics](02_Data/processed/W19_02/20261223_135515/W19_02_Grid_Diagnostics.csv), [joint convergence](02_Data/processed/W19_02/20261223_135515/W19_02_Joint_Convergence.csv), [axis sensitivity](02_Data/processed/W19_02/20261223_135515/W19_02_Axis_Sensitivity.csv), [bound diagnostics](02_Data/processed/W19_02/20261223_135515/W19_02_Bound_Diagnostics.csv), [put extension](02_Data/processed/W19_02/20261223_135515/W19_02_Put_Extension.csv), [put comparison](02_Data/processed/W19_02/20261223_135515/W19_02_Put_Comparison.csv), [fast-route contracts](02_Data/processed/W19_02/20261223_135515/W19_02_Fast_Route_Contracts.csv), [zero-dividend call audit](02_Data/processed/W19_02/20261223_135515/W19_02_Zero_Dividend_Call_Audit.csv), [Fourier convergence](02_Data/processed/W19_02/20261223_135515/W19_02_Fourier_Convergence.csv), [Fourier summary](02_Data/processed/W19_02/20261223_135515/W19_02_Fourier_Summary.csv), [final reference review](02_Data/processed/W19_02/20261223_135515/W19_02_Final_Reference_Review.csv); [grid-bound figure](04_Reports/weekly/figures/W19_02_Bound_Diagnostics.png), [axis-sensitivity figure](04_Reports/weekly/figures/W19_02_Axis_Sensitivity.png), [put-reference comparison](04_Reports/weekly/figures/W19_02_Put_Reference_Comparison.png), [zero-dividend call audit figure](04_Reports/weekly/figures/W19_02_Zero_Dividend_Call_Audit.png) |
| W19_03 hybrid-routing validation | [notebook](03_Code/W19_03_Hybrid_Routing_Validation.ipynb); [frozen policy](02_Data/processed/W19_03/20261223_150446/W19_03_Frozen_Policy.json), [source hashes](02_Data/processed/W19_03/20261223_150446/Source_Hashes.json), [historical benchmark](02_Data/processed/W19_03/20261223_150446/W19_03_Historical_Benchmark.csv), [historical summary](02_Data/processed/W19_03/20261223_150446/W19_03_Historical_Summary.csv), [updated references](02_Data/processed/W19_03/20261223_150446/W19_03_Updated_References.csv), [threshold search](02_Data/processed/W19_03/20261223_150446/W19_03_Threshold_Search.csv), [independent contracts](02_Data/processed/W19_03/20261223_150446/W19_03_Independent_Contracts.csv), [independent references](02_Data/processed/W19_03/20261223_150446/W19_03_Independent_References.csv), [independent benchmark](02_Data/processed/W19_03/20261223_150446/W19_03_Independent_Benchmark.csv), [independent summary](02_Data/processed/W19_03/20261223_150446/W19_03_Independent_Summary.csv); [policy comparison](04_Reports/weekly/figures/W19_03_Policy_Comparison.png), [latency comparison](04_Reports/weekly/figures/W19_03_Latency_Comparison.png) |
| W19_04 Asian ML minimal benchmark | [notebook](03_Code/W19_04_Asian_ML_Minimal_Benchmark.ipynb); [Monte Carlo labels](02_Data/processed/W19_04/W19_04_MC_Labels.csv), [ML benchmark](02_Data/processed/W19_04/W19_04_Asian_ML_Benchmark.csv), [summary](02_Data/processed/W19_04/W19_04_Asian_ML_Summary.csv); [accuracy figure](04_Reports/weekly/figures/W19_04_Asian_ML_Accuracy.png), [latency figure](04_Reports/weekly/figures/W19_04_Asian_ML_Latency.png) |
| W19 research progress report | [Markdown](04_Reports/weekly/W19_Research_Progress_Report.md), [HTML](04_Reports/weekly/W19_Research_Progress_Report.html), [PDF](04_Reports/weekly/W19_Research_Progress_Report.pdf) |

No separate Week_01_Submission directory is used. Word documents are intentionally excluded from this repository. References to the private Word learning record in research documents are historical; that file is not published here.

## Data and validation status

Six original CSV files are preserved without edits. JPM and VIX each contain 1,761 observations. DGS1 and DGS6MO each contain 1,827 observations, including 77 missing-value markers. Nasdaq supplies independent historical comparison data; the Alpha Vantage sample contains 100 recent observations outside the target period. Dividend events are included in the JPM CSV.

Read-only comparison matched 1,761 dates and found one opening-price discrepancy, one high-price discrepancy, and 1,684 volume discrepancies. No raw observations were corrected. Offline comparison and module import checks passed; a complete fresh online notebook run remains pending. Existing notebook outputs are historical execution evidence.

## Running the notebook

Use Python with pandas, numpy, yfinance, requests, python-dotenv and JupyterLab. Start Jupyter inside this project and open `03_Code/W01_API_Connection_Test.ipynb`. Paths resolve relative to the project root. Existing raw files are preserved by the export helper.

For live API requests, configure `FRED_API_KEY` and `ALPHAVANTAGE_API_KEY` locally through environment variables or an ignored `.env` file. Credentials are not included in the repository. Do not print request URLs or credential values into notebook outputs.

The reusable module is `03_Code/src/W01_data_extraction.py`. With `03_Code` on Python's import path, import `stock_data` and `fred_data` from `src.W01_data_extraction`.

## Next stage

Weeks 9–12 audited the synthetic Heston labels and compared Fourier pricing with ML. Weeks 13–14 benchmarked pricing accuracy/runtime and explored American-option early-exercise premiums with CRR trees. Week 17 developed adaptive Asian Monte Carlo precision allocation and tested a group-split BAW applicability policy. Week 18 compared Heston FDM calibration and hybrid-policy behavior. Week 19 added an evidence audit, revised accuracy and latency baselines, implementation priorities, and independent verification findings. Market calibration and hedging validation remain future work.
