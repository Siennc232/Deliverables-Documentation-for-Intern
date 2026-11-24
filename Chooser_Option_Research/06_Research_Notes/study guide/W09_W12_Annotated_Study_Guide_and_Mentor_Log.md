# W09–W12 — Annotated Study Guide, Numerical Reasoning & Mentor Communication Log

**Project:** Advanced Chooser Option Pricing Model with Real-World Data & Machine Learning\
**阶段：** Phase I — Synthetic Pricing / ML Surrogate / Numerical Validation\
**整理日期：** 2026-11-21\
**目的：** 理解每一步为什么做、结果能证明什么、不能证明什么，并积累研究沟通与面试素材。

> **总主线：** 我们一开始想证明 ML 能够快速近似 Heston Chooser 定价；Tyler 提醒我们先检查价格标签本身是否可信。W09–W12 因而从“模型表现好不好”，转向“被模型学习的理论价格到底准不准”，再检验改善训练标签是否真正提升 ML。

## A. 先把五种“误差”彻底分开

| Term | 简明定义 | 在实验中如何测 | 能回答什么 / 不能回答什么 |
|:---|:---|:---|:---|
| **Sampling Error** | MC 用有限随机路径产生的波动 | `mc_se`、独立种子、Path Convergence | 可以量化估计的随机不确定性；**不**包含时间离散化偏差 |
| **Discretization Bias** | Euler 把连续 SDE 切成有限时间步后的系统偏差 | CRN 252/504/1008 step contrasts、与高精度参考比较 | 有时间步敏感性证据；不同网格价格接近不等于严格无偏 |
| **Fourier Numerical Error** | 特征函数/积分截断/积分计算的误差 | cutoff 160→240；P₁/P₂ vs Lewis | 测同一模型下不同计算公式的一致性；不代表绝对误差上界 |
| **Training Label Noise** | 模型训练目标包含 MC 随机扰动 | 固定架构下 MC vs Fourier 训练标签 | 可以观察更换标签带来的结果差异；不能从单次实验准确归因所有模型误差 |
| **ML Approximation / Generalization Error** | 学习器不完美近似 Heston 映射 | Holdout Fourier reference MAE/RMSE，Stress 与 bootstrap | 只在**合成参数分布**范围内评估；不是市场定价质量 |

### 关键公式（面试时需要能够口头解释）

Monte Carlo 样本均值标准误：

$$SE(\bar X)=\frac{s_X}{\sqrt{N}}$$

这里的 $N$ 对 W06 抗变量（antithetic）的标准误估计，是**独立的成对样本数 `n_pairs`**，不是简单把正负路径当成独立样本。路径数扩大 4 倍时，SE 在其他条件不变的情况下约下降一半。

固定系数 Control Variate：

$$\hat V_{\rm CV}(\beta)=\bar H-\beta(\bar G-V_{\rm BSM}),\qquad
\beta^*=\frac{\mathrm{Cov}(H,G)}{\mathrm{Var}(G)}.$$

W06 取 $\beta=1$；这只是一个特例，不是普遍最优。理想情况下可以用**独立 pilot simulation** 估计 $\beta^*$，但它只减少方差，不能消除 Euler Bias。

Fourier 对照后的差异与标准化：

$$d_i=V_{\mathrm{MC},i}-V_{\mathrm{Fourier},i},\qquad
Z_i=\frac{d_i}{SE_{\mathrm{MC},i}}.$$

注意：**单个 \|Z\|\<1.96 仅说明差异可以由 MC Sampling Error 解释**，不是证明“价格准确”；对 1,000 个案例同时比较，也会自然出现一些超出 1.96 的 Z。

审核用保守 Sampling Target：

$$\text{Relative 95% MC half-width}=\frac{1.96 SE_{\mathrm{MC}}}{|V_{\mathrm{Fourier}}|}\times 100\%\leq 0.1\%.$$

这是我们为 W11 设置的**筛选标准**。Tyler 给出的 0.05%–0.1% 是对**总标签误差**的经验性目标，不等于规定 MC 置信区间半宽必须小于某个固定值。

## B. W09 — 为什么先做 Label Audit？

**我的初始担忧：** W07 Test MAE 虽然远低于 BSM，但这些 Heston Targets 是由 Monte Carlo 生成的。若 Labels 不够精确，ML 的漂亮 Test MAE 可能只是相对于有噪声参考的表现。

**我实际做的事：** 全数据 **10 项一致性检查**；按 split 检查 MC SE、相对 SE、Feller 状态；选择 16 个案例重跑原始 W06 函数，审计 BSM Control Variate。

**结果：** 1,000 Labels 的一致性检查全部通过；16 个重跑的最大价格差异 **1.58e-12 USD/share**；β=1 CV 在 **9/16** 个选定案例降低 SE。Train Median Relative SE **0.544%**，Validation/Test/Stress 约 **0.25%–0.27%**。

**重要理解：** 一致性与可复现性 ≠ 真实数值精度。`feller_met=False` 表示方差过程有接近零的可能性，**不**表示该价格“必定错误”。

**Interview recall：** “I first audited the numerical targets and discovered that variance reduction was not uniform across parameter regimes.”

## C. W10 — 为什么同时增加 Paths 和 Steps？

**Paths** 影响 Sampling Variance；**Steps** 影响 Numerical Discretization。二者不能互相替代。

| Experiment | Setup | Observation | Research judgment |
|:---|:---|:---|:---|
| Path Convergence | 4,096 → 16,384 → 65,536 paths; 252 steps | 路径增为四倍，SE 约减半 | MC Sampling 机制符合理论；不保证 Euler 无偏 |
| CRN Time-Step | 252 / 504 / 1008 steps | 与同一个 Brownian 路径耦合，差异 SE 更小 | 比独立模拟直接相减更有效地检测网格差异 |
| Case 626 Replications | 3 new seeds, 16,384 paths each | Δ = +0.003735 ± 0.001099 (SE), z=+3.40 | 小幅可重复检测的 step sensitivity，**不是已知绝对 Bias** |
| Case 906 Replications | 3 new seeds | Δ = −0.018390 ± 0.019383 (SE), z=−0.95 | 最初较大的网格差异没有独立复现 |

**CRN (Common Random Numbers)** 的直觉：如果两种时间网格使用同一套随机扰动，计算二者差值时，一部分随机波动互相抵消。它让比较更敏感，但不能凭这一招消除系统误差。

**Interview recall：** “One apparently large time-step effect disappeared under independent replication. I revised the conclusion rather than treating a single significant result as definitive.”

## D. 与 Tyler 的关键沟通：从 Accuracy 目标到 Fourier 方法

我当时向 Tyler 提出两个有依据的问题：

1.  对 Synthetic Heston Labels，什么绝对/相对误差可以被认为足够准确？
2.  增加 MC paths 和 time steps 仍不能直接建立 absolute accuracy；是否应采用独立 Heston pricing benchmark？

**Tyler 的答复（2026-11-17，按原意记录）：** 没有统一标准；如果 ML 相对误差目标是 **1%**，经验上希望标签误差在 **0.05%–0.10%** 左右，至少比 ML Error 低一个数量级；当前精度不足可能导致拟合 MC 噪声。**Independent Fourier Transform Benchmark 很有必要**。β=1 的问题是正常的，可后续优化，不必现在优先做。

**我如何改变计划：** 不再把额外 ML Hyperparameter Tuning 当作眼前任务；先 W11 Fourier Check → W12 独立积分表达式验证 → 再做最终 ML 影响评估。

**特别注意：** Fourier 的方法选择来自 Tyler；“保留原模型，另训 Fourier 标签对照”和“做 Bootstrap”是我们根据实验主动设计的后续研究，不应归功于 Tyler 已经批准。

## E. W11 — Fourier Benchmark 与 MC Label Accuracy

### E1. 为什么 Simple Chooser 可以拆成两个 European Vanilla？

W06 的 payoff 分解对应：

$$V_{\rm chooser}=C_{\rm Heston}(S,K,T_2)+P_{\rm Heston}(Se^{-q\Delta},Ke^{-f\Delta},T_1),\quad
\Delta=T_2-T_1.$$

这里的 $f=(r_2T_2-r_1T_1)/\Delta$ 是 Choice Date 后的隐含 Forward Rate。第二部分是**Choice Date 到期的调整后 Put**，而不是直接将最终到期的 Call 和 Put 相加。当前有效条件是 European Simple Chooser、确定性利率和连续 Dividend Yield；改变合约假设时应重新推导。

### E2. Characteristic Function 的作用

Fourier 直接使用风险中性下 $\log S_T$ 的 Characteristic Function 来积分计算 Call/Put，不需要逐条生成 Heston Paths。它是**独立于 W06 MC 随机路径**的定价方法。它可能更快、更稳定，但仍然有 Fourier Integration 与模型设定的误差来源。

### E3. 数值验证是怎样一步步建立的？

- Baseline Fourier Price **28.91517455 USD/share**；Upper Limit 160→240 在基准情景下稳定。
- Near-GBM Fourier Price **29.82909046**，BSM Reference **29.82901784**，差 **7.262e-05 USD/share**。
- 从 **4 案例 → 38 筛选案例 → 完整 1,000 案例**。不能只看有异常的 38 案例就把结果推广到全体。
- 全量 1,000 个 z-score 的 Mean **−0.002519**、SD **0.996646**、Median \|z\| **0.69435**、**51 个**超出 ±1.96。
- **0/1,000** 通过我们制定的 0.1% Relative 95% MC Sampling Half-Width Gate。它衡量的是**当前 MC 数据的不确定性**，不是说 1,000 个 Actual Pricing Errors 全部大于 0.1%。

按 split 的 Median Observed MC–Fourier Difference：Train **0.3448%**、Validation **0.1785%**、Test **0.1758%**、Stress **0.1747%**。这些是**实际价格差异的绝对值中位数**；不能把它们直接当成 Euler Bias。

**Interview recall：** “The standardized discrepancies had approximately unit variance and a near-zero mean, which supported sampling error as a plausible aggregate explanation without ruling out local discretization effects.”

## F. W12 — Lewis Cross-Check 与 Controlled Retraining

### F1. 为什么还要一个 Lewis Integral？

W11 的 $P_1/P_2$ 与 W12 的 Lewis Inversion 都来自 Heston Characteristic Function，但积分表达式不同。若它们在各种参数条件下价格一致，就降低了某个特定 Inversion Formula 实现错误的担忧。

**结果：** 全部 **1,000** 个合成情景通过交叉计算；最大 absolute discrepancy **4.202754e-06 USD/share**，最大 relative discrepancy **6.505347e-06%**。但它们使用相同 Characteristic Function 和合约分解：**Agreement is not an independent proof of absolute Heston pricing accuracy.**

### F2. “Label 精度变好，ML 就会变好吗？”——我们主动提出的对照

为了只改变 Training Target，保持以下因素不变：**原有 HGB Correction 架构、11 个特征、Hyperparameters、Train/Validation/Test/Stress 划分、Fourier Evaluation Reference**。

| Split | MC-trained MAE | Fourier-trained MAE | Point improvement | Paired bootstrap 95% CI (USD/share) |
|:---|---:|---:|---:|:---|
| Validation | 0.91760 | 0.88221 | 3.86% | [−0.011157, +0.083234] |
| Test | 1.02538 | 0.98539 | 3.90% | [−0.016554, +0.097380] |
| Stress | 1.62941 | 1.59366 | 2.19% | [−0.040587, +0.109037] |

由于三个 CI **都包含 0**，我们不能说 Fourier-Training 的改善“显著”；也不能说“它完全没有帮助”。**最严谨的表述是：观察到小幅、方向一致的点估计改善，但证据不足以证明稳定优势。**

另一个容易遗漏的细节：Test Median Relative Error 从 **1.57690% → 1.60785%**，反而略微恶化；Test P90 从 **5.75824% → 5.45605%**，有所改善。因此不能只讲 MAE。

**Bootstrap 怎么解释？** 对同一组测试 Case 的两个绝对误差做 Pairwise Difference（MC-trained Error − Fourier-trained Error），然后重抽这些差值。CI 包含零，表示在这一给定实验条件下，点估计的改善并不稳固；Bootstrap 没有重训模型，不能覆盖整个训练过程的不确定性。

### F3. 图表阅读

![W12 95 percent relative MC half-width distribution by split](../04_Reports/weekly/figures/W12_Label_Precision_by_Split.png)

图中蓝色水平虚线 **0.1%** 是我们暂时制定的 Sampling Half-Width Target；不是 Tyler 直接规定的 95% CI 标准。

![W12 paired bootstrap improvement](../04_Reports/weekly/figures/W12_Bootstrap_MAE_Improvement.png)

Bootstrap 图中三个区间都穿过 **0**；蓝点在零右侧，代表 Fourier-trained 的平均误差**点估计**较小，而不是“显著获胜”。

## G. 历史 Mentor Interaction & Research Decision Log（W01–W12）

> 记录规则：下面每条严格区分 **My Question / Action（我提出或做的）**、**Mentor Feedback（导师实际反馈）**、**Decision（我的调整）**。对没有可靠记录的周次，不补写导师没说过的话。

| Week / period | My action / research question | Tyler's documented feedback | My decision and learning |
|:---|:---|:---|:---|
| **W01** Data acquisition | 历史 2018–2024 数据哪些 API 能覆盖？不同数据源如何核对？ | W01 原报告明确记载：**建议增加 Nasdaq Historical JPM Quotes 作为独立交叉验证数据源** | 保留 Yahoo/FRED 为主源、Nasdaq 作核对；不把 Alpha Vantage 的 100 日数据当 7 年数据 |
| **W02** Preprocessing | 解决 FRED 和 JPM/VIX 日期不一致；标记缺失率数据 Forward Fill | **现有材料未记录具体新建议** | 数据质量/缺失标识保留，确认时间对齐后才生成特征 |
| **W03** BSM baseline | Chooser 在 Choice Date 比较的是 continuation values 还是最终 realized payoff？ | **现有材料未记录具体新建议** | 用 Put-Call Parity 验证 European Simple Chooser 分解；区分真正的 Choice Date Put Leg |
| **W04–W05** Frictions and ML scope | 我向 Tyler 提出：静态成本是否足够？是否现在做 Hedging 和 Calibration？ML 是否学习无摩擦理论价？ | 后续研究报告记录：静态 Execution Friction 可做初步扩展；理论定价与 Hedging / Calibration 分开 | 先保留简单交易费用示例，W06–W08 聚焦 frictionless Heston Pricing Surrogate |
| **W06–W08** ML & Greeks | 我发现 HGB Correction 在合成价上优于 BSM，但 ML Gamma 可能为负且对 Bump 敏感 | **Nov 10:** 纯 Pricing Surrogate 可把 Greeks 列为局限且不用于 Hedging；需要提高标签精度；先 Audit 再 Calibration；不优先调 ML 参数 | 保存 W07 Model 作参考，W08 Greeks 明确标 limitation；启动 W09–W10 |
| **W09** Label audit | 10 项一致性、按 split 的 MC SE、16 个 Selected Cases 的 CV 效率 | **无独立当周新回复；属于 Nov 10 任务的执行** | 发现 β=1 CV 并非各参数情景都高效，记录而非立刻重写 |
| **W10** Precision & convergence | 为什么增加 Paths 仍无法证明 Euler Bias？Case 626/906 Step 敏感性是否稳定？ | **Nov 17:** 没有统一误差标准；目标标签 Error 0.05%–0.1%（假设 ML target 1%）；Fourier Benchmark 很有必要；β 优化放后面 | 将原本的 Market Calibration 顺序后移，先 Fourier cross-check |
| **W11** Fourier & ML evaluation | 将全部 1,000 个 MC Labels 与 Fourier 比较，再用同一个 W07 Model 评估更清晰的参考价格 | **此阶段未收到新的 Tyler 评价**；工作直接落实 Nov 17 的指导 | 建立 Fourier Candidate Benchmark；提出受控更换训练标签，而不做 Hyperparameter Tuning |
| **W12** Independent inversion & closeout | Lewis vs P₁/P₂ 对照 1,000 个 Case；固定架构 Retraining + Paired Bootstrap | **此阶段未收到新的 Tyler 评价** | 不宣称统计显著 ML 提升；保留 W06/W07 原始结果；Phase I 数值研究收尾，请导师定下一阶段 |

### 未来每周固定填写的 Communication Template

1.  **My initial interpretation:** 我当时认为研究问题是什么？具体假设是什么？
2.  **What I did:** 哪些实验是我主动设计并执行的？使用了哪些参数、对照组和评价指标？
3.  **Evidence:** 得到了什么数值？哪些结果反驳或削弱了我原来的猜测？
4.  **Question to Tyler:** 我基于什么证据提出哪个判断性问题？
5.  **Tyler's reply:** 准确记录原意，避免写成导师批准了未经讨论的方法。
6.  **Decision / action:** 我怎么改变研究顺序或实验设计？哪些假设尚未证实？
7.  **Interview one-liner:** 用 1–2 句可核实的英文描述 Communication & Research Judgment。

## H. 研究面试的 Communication 讲法

**Situation（背景）**：I was training a machine-learning surrogate for synthetic Heston chooser prices. The model looked promising against BSM, but the labels came from Monte Carlo simulations.

**Task（真实难点）**：My mentor challenged whether those labels were sufficiently precise and advised against extensive tuning before validating the pricing reference.

**Action（主动行动）**：I audited label quality, used independent random seeds and common random numbers for convergence tests, sought a numerical-accuracy guideline from my mentor, and implemented Fourier inversion with a second Lewis representation. Then I held the ML architecture fixed to isolate the effect of replacing noisy training labels.

**Result（结果但不夸大）**：Across 1,000 scenarios the two Fourier representations agreed extremely closely. The Fourier-trained model had around 3.9% lower test MAE as a point estimate, but its paired-bootstrap confidence interval included zero.

**Reflection（成熟判断）**：The exercise taught me to distinguish the reliability of the target from the generalization of the surrogate and to revise conclusions after replication rather than optimizing against an unreliable benchmark.

**不该说：** “We proved exact Heston labels / fixed the pricing model / significantly beat the previous model / calibrated JPM options.”

## I. Phase I Closeout Checklist & Next Mentor Discussion

- [x] W09 dataset audit and control-variate diagnosis.
- [x] W10 independent path and paired time-grid experiments; repeat sensitive cases.
- [x] W11 Fourier Heston benchmark; 1,000-case MC–Fourier audit.
- [x] W11 controlled label swap / preliminary ML comparison.
- [x] W12 Lewis cross-formula validation on 1,000 cases, bootstrap and reproducible summary.
- [ ] **Not completed:** High-confidence total-pricing-error bound, real JPM option quote acquisition and style-consistent Heston Market Calibration.
- [ ] **Not completed:** Hedging-ready Greeks, dynamic delta hedging, execution-adjusted direct ML labels.

**建议下次只请 Tyler 判断两个核心方向：**

1.  在继续核对 Fourier Formula / integration 的前提下，是否可以把 Fourier-based Synthetic Prices 正式作为之后的 ML Training Reference？
2.  你是否希望下一阶段优先开展 **JPM Vanilla-Option Market Calibration**（先解决 American/European exercise 与 dividend assumptions），还是先研究 **shape-consistent pricing/Greeks**？

**研究边界：** Phase I 的研究成功是把合成数据的数值可靠性与 ML 模型效果分开衡量，**不是**在真实 JPM 市场上实现可交易的 Chooser 定价系统。

## J. Evidence & File Organization

- Original W06 / W07 / W08 notebooks and CSVs: existing repository, **not overwritten**.
- W09–W10 original audit / convergence report: `04_Reports/weekly/W09_W10_Combined_Research_Progress_Report.md`.
- W11 audit outputs: `02_Data/processed/W11_Fourier_Label_Audit.csv`, `W11_Full_Fourier_Label_Audit.csv`, and `W11_W07_Fourier_Validation.csv`.
- W12 outputs: `W12_Fourier_Cross_Validation.csv`, `W12_Fourier_Cross_Validation_Full.csv`, `W12_ML_Model_Comparison.csv`, `W12_Bootstrap_Summary.csv`, `W12_ML_Predictions.csv`, and `W12_Phase_I_Final_Metrics.csv`; the comparison model is `03_Code/models/W12_Fourier_Comparison_Model.joblib`.
- Combined reports: `04_Reports/weekly/W09_W10_Combined_Research_Progress_Report.md` and `W11_W12_Combined_Research_Progress_Report.md`, with HTML and PDF exports.
- W09–W12 figures are included under `04_Reports/weekly/figures/`.

**Data provenance note:** Numerical values in these notes are transcribed from the user's executed notebook outputs in this conversation and verified against the prior W09–W10 report where available. They are **not a fresh independent rerun** of all numerical experiments.
