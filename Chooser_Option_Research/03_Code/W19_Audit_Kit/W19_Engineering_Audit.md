# W19 工程审查与代码修改建议

**Chooser Option Research　2026 年 12 月 21 日**

审查对象为 [GitHub main 的 W18 快照](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/tree/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research)，提交 `8c94c8a`。本文按提供的 Tyler 反馈采用 1–5 bps、买卖价差的 10%–20% 和交互 P95 约 100 ms 作为项目参考。文中的分组、抽样规模、预警阈值和验收顺序属于实施建议。

## 1. 先决定哪些代码值得改

| 优先级 | 证据 | 建议动作 | 复测时看什么 |
|---|---|---|---|
| P0 | W17、W18 断点文件分别与各自最终 CSV 逐字节一致。恢复逻辑只检查 Case_ID | 固定旧结果。把新试验的配置、输入和版本写入独立目录 | 改一次网格或容差后，旧记录复用数为 0。同配置中断再启动，定价字段与完整运行一致 |
| P0 | W18 模型价与参考价存在差异，参考价本身也随网格变化 | 优先检查编号 73、74、194、6 个不稳定 Put 及独立价格下界案例 | 每条记录同时给出原价、网格差、边界检查和处理状态 |
| P0 | 测试集中 18 次快速选择均为零股息 Call，另外 30 次回退 | 保留旧阈值作为基线。独立测试分红 Call 和 Put，并加入简单规则对照 | 各组覆盖率、误放数、未决数、实际整条请求耗时 |
| P1 | W13 向量化 Lewis 测试集最大差异 0.04491 bps，单笔函数 P95 为 0.229 ms | 先抽取这条完整链路做第一个可交互的定价示例 | 固定样本结果，启动后首笔与预热后 P95 分列 |
| P1 | W17 两组自适应 Asian MC 均有 0/15 个抽样半宽落在 5 bps 内 | 先验证一小组参考标签的精度，再决定 ML 的比较范围 | 分开报告标签半宽、离散误差、ML 误差、耗时和离线成本 |
| P1 | 仓库没有可运行的 Streamlit 入口，18 份 Notebook 依赖桌面路径 | 先确定界面源码所在版本，再打通统一入口、依赖和离线测试 | 在全新目录和环境中完成一次示例报价，保留失败日志 |

**建议先交付的结果**是一个能重复运行的审查基线、一张逐合约问题表，以及一个小规模独立验证设计。W19 的第一轮无需重训 Chooser 模型或重跑 2,400 个恒定波动率场景。

## 2. 现有证据和准确率

### 如何读表

分母是同一合约的完整参考权利金。每列为差异不超过指定 bps 的条数，除以该行 N 即为比例。价格单位为 USD/share。测试集、压力集、全网格和筛选子集分别统计，行与行之间有重叠。

| 定价比较 | N | 1 bp | 5 bps | 10 bps | 20 bps |
|---|---:|---:|---:|---:|---:|
| Chooser，W06 MC 对 W11 Fourier，测试集 | 150 | 8 | 29 | 45 | 82 |
| Chooser，W07 MC 标签 HGB，测试集 | 150 | 0 | 3 | 5 | 7 |
| Chooser，W12 Fourier 标签 HGB，测试集 | 150 | 0 | 2 | 5 | 10 |
| Chooser，W13 向量化 Lewis，测试集 | 150 | 150 | 150 | 150 | 150 |
| Chooser，W13 向量化 Lewis，压力集 | 100 | 100 | 100 | 100 | 100 |
| W17 BAW 美式全价对 CRR，全网格 | 2,400 | 567 | 1,064 | 1,288 | 1,580 |
| W17 决策树选中 BAW 的合约 | 250 | 83 | 170 | 191 | 204 |
| W18 混合定价对 FDM，全部场景 | 216 | 34 | 68 | 77 | 115 |
| W18 混合定价对 FDM，按原规则稳定 | 210 | 34 | 67 | 76 | 113 |
| W18 快速路径，独立测试中选中 | 18 | 10 | 16 | 16 | 18 |
| W18 欧式调整校准，合成留出集 | 6 | 0 | 0 | 2 | 4 |
| W18 直接美式校准，合成留出集 | 6 | 0 | 3 | 5 | 6 |

**Chooser。** W13 的 [精度表](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/02_Data/processed/W13_Accuracy_Benchmark.csv) 保存百分数，乘 100 后得到 bps。向量化 Lewis 的测试和压力集最大差异分别为 0.04491 和 0.02183 bps，两组全数通过可由最大值推得。对照为 W11 的 Fourier 数值价格。W12 的 HGB 使用 Fourier 标签后，测试 MAE 从 1.02538 降至 0.98539 美元，5 bps 内的样本从 3 份变成 2 份。均值改善和严格报价覆盖率需要分列。

**美式全价与提前行权溢价。** W17 原规则比较提前行权溢价，同时加入网格变化缓冲。按 5 bps 的全价口径，250 份里有 170 份通过。若只取提前行权溢价的差额，再除以完整 CRR 美式价格，结果是 189 份。两项分开放在 `accuracy.csv`。在参考价低于 $0.01 的 25 份中，5 bps 内有 0 份，绝对误差中位数为 $0.000017。参考价至少 $10 的 136 份中，120 份落在 5 bps 内。保留所有正价格的原始比率，并并列展示美元误差。

**统一计算。** [W17 BAW](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/02_Data/processed/W17_BAW_Policy_Heldout_Test.csv) 和 [W18 混合定价](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/02_Data/processed/W18_Heston_Policy_Heldout.csv) 的旧容差为 $0.02 与欧式价格的 0.2% 取大值。20 bps 对应其中的相对项。新评估用美式合约自身的参考价格。以 $20 为例，1 bp 为 $0.002，5 bps 为 $0.01。低价合约的绝对容差须单独注明。

```python
from audit_w19 import bps, spread_result

error_bp = bps(model_price - reference_price, reference_price)
# 价差检查要求合约、观察时间、币种、单位和目标价格已匹配。
spread_flags = spread_result(model_price, reference_price, bid, ask)
```

参考价为零时 bps 留空。负参考价和非有限值触发输入检查。价差检查用严格小于 10% 和 20% 两档，缺失或非正价差留空。W14 [JPM 快照](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/02_Data/processed/W14_JPM_Option_Chain_20261202T032634Z.csv) 共 484 条，287 条符合原报价有效规则，193 条通过相对价差筛选且价差为正。W18 采用合成报价。市场价差达标率目前为 N/A。后续按合约、估值时间和市场快照关联，用中价作市场拟合目标时，另列数值基准误差。

### W18 最值得复测的案例

| Case_ID | 观察结果 | 下一次测试 |
|---|---|---|
| 73、74 | 两份零股息 Call 的差异为 15.32、18.51 bps，相邻美式网格变化为 44.77、63.18 bps | 固定参数，比较欧式解析价、欧式 FDM、美式 FDM 和各网格提前行权溢价。先定位数值残差 |
| 194 | 混合价比 FDM 低 $2.925259，FDM 自身又比内在价值低约 $0.000054 | 单独记录两种定价输出和内在价值，检验网格收敛及到期前立即行权约束 |
| 134、158、169、170、174、206 | 六个 Put 触发原美式网格变化阈值。134、169、170、206 也出现在测试回退集中 | 每次只加密时间、标的价格或方差中的一个维度，保存成本和相邻变化 |
| 独立 bounds 表 | K/S = 1.2、q = 0 的 Put 低于内在价值 $0.000103 | 作为独立回归用例保留。与 194 的参数配置分开追踪 |

在 216 条记录里，直接使用混合定价有 8 条低于内在价值，FDM 有 1 条低于内在价值。这里用原边界实验的 $0.000001 数值容忍度。保存 `raw_price`、`intrinsic`、`grid_change` 和 `status`，保留边界修正前的值。

**参考价敏感性。** 将旧规则中的四分之一预算换成 5 bps 的四分之一，即 1.25 bps，同时要求相邻美式网格变化和欧式解析对照差都在这个范围内，216 份中有 36 份通过该项检查。再要求混合价差加两倍网格变化落入 5 bps，剩 5 份。它们是复用旧安全缓冲后的诊断计数，供确定网格加密顺序。独立测试快速路径的原始差异是 16/18 在 5 bps 内，沿用上述两道筛选是 2/18。参考价稳定性筛选与价格边界检查独立执行。

## 3. 延迟如何验收

| 数据来源 | 样本 | 中位数 ms | P95 ms | 计时范围 |
|---|---:|---:|---:|---|
| W13 Lewis Vectorized | 20 | 0.178 | 0.229 | 固定单笔，预热后函数调用 |
| W13 Fourier-HGB | 20 | 1.815 | 2.649 | 固定单笔，预热后函数调用 |
| W17 Asian Production MC | 15 | 169.15 | 484.27 | 各场景各一次的耗时分布 |
| W18 选中的快速计算 | 18 | 2.12 | 17.76 | 各场景记录的快速计算部分 |
| W18 回退 FDM | 30 | 2,110.96 | 3,947.14 | 各场景最后一次参考价计算 |
| W18 混合规则估计 | 48 | 427.55 | 3,711.30 | 快速计算加被选中的 FDM 分项时间 |

[W13 第 6 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W13_ML_Fourier_Benchmark.ipynb) 的历史计时先预热并限制线程。W18 的 `Reference_Runtime_s` 在网格加密时被最后一档计时覆盖，`Estimated_Policy_Runtime_s` 用来估算开销。48 笔里有 30 笔分项合计超过 100 ms。35.40% 表示这批数据的估计总耗时降幅。完整输入、排队、网格搜索、回退、序列化和界面渲染尚待统一计时。

**网格取舍。** 基准 Put 的 100 档耗时 75.20 ms，相对 400 档差 11.79 bps。200 档耗时 657.33 ms，相对 400 档差 3.18 bps。这是一个合约的网格对照。建议将 100 档作为候选配置，与 200、400 档做分层对照后再决定适用范围。

**建议的复测协议。** 单笔交互、批量研究、校准分别建表。首笔冷启动单列。每个测试组合可先预热 20 次、正式测 200 次，使用同一批打乱的合约，分三轮复测，再按精度与时延波动决定是否增加样本。记录机器、线程、版本、批量、缓存、请求编号、路径、错误码和状态。慢任务单独记录完成时间。

```python
from audit_checks import measure, summary

# call_once 接收一笔请求，等待本次操作完成后返回 Outcome。
# 请求序列前 20 条为预热，后 200 条为正式测量。
raw = measure(call_once, requests, warmup=20)
metrics = summary(raw, deadline_ms=100)
```

`measure` 计时范围由传入的同步函数决定。给它传定价函数即可量到内核时间，传完整客户端操作可量到客户端返回时间。界面层另测从点击到结果展示。超时由实际客户端或 worker 处理。对每个正常请求，按编号离线关联参考值，再统计「成功返回且 ≤100 ms 且通过适用精度标准」占全部有效请求的比例。分开列出错误、超时、待计算、数值待核验和有效报价，保留每类的分母。

## 4. 按文件定位代码

单元格按 Notebook 文件内从 1 开始的顺序编号，含 Markdown。仓库共有 153 个文件，19 份 Notebook、59 份 CSV、2 份模型文件、1 个独立 Python 模块。审查包中的 `notebook_inventory.csv` 列出每份 Notebook 的函数和文件名引用，动态生成的 W14 快照路径在下表补充。

| 代码与数据流 | 优先保留的逻辑 | 建议抽取或检查的地方 |
|---|---|---|
| W01 → 原始行情 → W02 → 对齐及特征表 | 已有 [W01_data_extraction.py](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/src/W01_data_extraction.py) 和 W01 项目根目录查找 | 合并 `stock_data`、`fred_data` 副本。测试用固定 CSV，联网更新作独立命令 |
| W03、W04、W05 读取 W02 | BSM Chooser、Heston MC 和 20 日波动率预测 | 保留 W05 的分割日期和 `target_end` 约束。波动率误差单列 |
| W06 → W07 → W08、W09–10 | 合成样本、W07 模型、敏感性与 MC 标签审查 | W06 与 W09–10 重复的 `bsm_option`、`bsm_chooser`、`heston_chooser_cv` 先做同输入回归，再合并 |
| W11 → W12 → W13 | P1/P2、Lewis 两条对照和向量化实现 | W13 从 W06、W11、W12 动态加载函数，读取 W07 与 W12 模型。先移出特征函数与向量化积分 |
| W14 → W16 → W17 BAW | `crr_price`、`baw_price`、一维 FDM | W16 还生成 `W17_1D_FDM_Pilot.csv`。保留生成者和数据版本，按用途分组 |
| W15 → W17 Asian | `heston_asian_mc`、`adaptive_asian_mc` | 复用 antithetic pair、独立 pilot 和 SE 计算。W17 两个模式共用固定路径结果 |
| W14、W16 与 W17 的 CSV → W18 American | 美式引擎、网格诊断、阈值实验 | 把单次求价、离线参考生成、规则训练拆成独立函数，避免每次请求都跑完整 benchmark |
| W14、W16、W18 American → W18 Calibration | `adjust_american_quote`、`calibration_residuals` | 记录拟合样本 ID、调整有效标记、参数边界、优化状态与统一重定价网格 |

### 改动 A　先消除路径与 Notebook 执行依赖

18 份 Notebook 写死了 `Path.home() / "Desktop/Chooser_Option_Research"` 或等价路径。W13、W16、两份 W17 和两份 W18 共 6 份通过 AST 与 `exec` 加载其他 Notebook 的函数。建议保留历史 Notebook 的输出，先在新模块中抽出同名函数，再对照旧结果。

```python
from pathlib import Path

def project_root(start: Path) -> Path:
    here = start.expanduser().resolve()
    for base in (here, *here.parents):
        for candidate in (base, base / "Chooser_Option_Research"):
            if all((candidate / sub).is_dir()
                   for sub in ("02_Data/processed", "03_Code")):
                return candidate
    raise FileNotFoundError("Pass the project folder explicitly")
```

脚本支持 `--project`，Notebook 可传 `Path.cwd()`。用仓库根、项目根、`03_Code`、含空格的临时目录分别测试。将新输出放在独立实验目录。W01–W18 的原 CSV 和模型作为只读对照。

### 改动 B　防止改配置后复用旧结果

[W17 BAW 第 5 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W17_BAW_Applicability_Grid.ipynb) 和 [W18 American 第 11 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W18_American_Heston_FDM.ipynb) 把已存在的 Case_ID 加入完成集合。两份 checkpoint 都已覆盖全部场景。直接改 `ABS_TOL`、`REL_TOL` 或网格，再运行整个单元格，可能跳过全部定价。

```python
from audit_checks import run_key

key = run_key(
    revision=source_revision, engine="american_heston",
    params={"valuation_date": as_of, "input_sha256": data_digest,
            "caselist_sha256": grid_spec_digest, "scheme": scheme},
    grid=ordered_grids, tolerances={"unit": "premium_bp", "limit": 5},
    seed=seed, versions=dependency_versions,
)
checkpoint = runs_dir / key / "checkpoint.csv"
```

`source_revision` 应指向实际运行的代码，存在未提交修改时再加入源码摘要。对每一行校验配置键、合约参数、Case_ID 和状态，允许重试失败记录。写入同目录临时文件后原子替换。仅修改统计标准时，优先从原始价格重新统计。调整数值计算或影响选网格逻辑时，新建实验版本。

### 改动 C　给 W13 一条干净的调用路径

从 [W12 第 2 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W12_Final_Validation.ipynb) 保留 `w12_heston_cf`，从 [W13 第 4 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W13_ML_Fourier_Benchmark.ipynb) 保留 `quadrature_grid`、`lewis_vectorized_call`、`price_lewis_vectorized`。建议第一版固定 `n=128`、`upper=240`、`chunk_size=512`，保持原验证样本和 P1/P2 基准。对积分节点缓存使用有限容量，仅接受预先验证的配置。批量输入按相同方式分块。

- 输入先核对 `0 < T1 < T2`、正的 S 与 K、有限利率、方差、均值回复参数、相关性及非空批次。旧代码计算远期利率时分母为 `T2-T1`。
- 对同一合约比较单笔、批量和跨分块边界的结果。测试尺寸可用 1、511、512、513。打乱行顺序后按 case_id 恢复，对比输出。
- W07 和 W12 的 HGB 学习归一化价格修正，推理为 `BSM + S × correction`。保存训练时的特征顺序、目标尺度和版本。保留 W13 的重建检查，模型加载留在独立比较入口。

### 改动 D　给 W18 划清实时输入与离线评估

[W18 第 9 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W18_American_Heston_FDM.ipynb) 的 `evaluate_hybrid_case` 同时计算快速价和多档 FDM。第 13 格训练阈值，第 14 格按记录时间估计节省。部署时应拆为三步。

1. **在线选择。** 只允许明确的合约类型和参数域。W16 与 W18 的 QuantLib 设置函数都采用 `Call if kind == "call" else Put`，需先拒绝拼写错误。锁定估值日期、日计数和市场快照。现有固定日期是 2024-12-31，两个函数都写入全局 `evaluationDate`。建议用隔离进程或串行保护并在退出时恢复原值。
2. **定价与异常处理。** 快速路径只读请求时可获得的变量。价格非有限、违反边界或处于未验证参数区间时，切换到有预算的后备计算。预算不足时返回明确状态，保留任务完成时间。切换过程中记录原因和实际消耗。
3. **离线复核。** 生成独立高精度参考并关联请求 ID。第 14 格的 30 个回退价和对照价取自同一列，因此差值按构造为零。评估回退路径应另用更细网格或独立参考。在线规则里使用已知代理量估算预算，离线验收始终用完整参考价做分母。

原门槛 `0.165264` 依赖 W18 的旧容差定义。改了分母就重新训练，保留旧策略用于比较。新实验同时评估「全部直接 FDM」「零股息 Call 使用解析欧式价」「原阈值」「新阈值」四组。用独立的股息率、期限、初始波动率组合划组，覆盖有股息 Call、Put、边界附近和域外参数。冻结规则后只运行一次最终留出检验。某一类没有快速选择时，该类误放率显示 N/A。

### 改动 E　把校准实验保持在可解释的规模

[W18 Calibration 第 4 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W18_Heston_Calibration_Comparison.ipynb) 当前让两种方法共同使用 `Adjustment_Valid` 的 18 条拟合数据。24 条合成报价的调整都成功。未来真实报价发生调整失败时，保存完整的直接校准样本、共同子集和排除原因。分别计时 BAW 反解、优化器与统一重定价。原先的 0.820 秒和 83.853 秒只覆盖优化器。若延续这项工作，先在完全相同的 18/6 分割下比较原初值与欧式拟合初值，复核所有六个留出误差、总耗时和函数调用次数。

## 5. Asian ML 最小对照

W17 的 15 个基础场景由 5 个 K/S 和 3 个 ξ 组成。60 行包括两套模式及重复使用的固定路径结果。研究模式 9/15 达到旧目标，生产模式 15/15 达到旧目标。用 `1.96 × SE / |price| × 10,000` 换算后，两套自适应配置均为 0/15 满足 5 bps 的抽样半宽。半宽描述抽样不确定性，价格偏差和时间步长误差另行测量。

| 步骤 | 最小实施方案 | 记录或停止条件 |
|---|---|---|
| 先检查标签 | 固定 W15 的 12 次观察和欧式算术平均 Call。选平值、轻度虚值和高 ξ 样本，用独立种子比较 252 与 504 步 | 保存 SE、半宽、步长差异、路径数、触顶与耗时。按预算决定可辨别的差异范围 |
| 再决定规模 | 小试可先取 96 训练、24 验证、24 测试、12 压力，按合约族分组，先估测标签总成本 | 样本量为起点。保留极端和未达标样本的计数。参考噪声过大时，把结论限定在可分辨精度 |
| 固定一个模型 | 复用 HGB 算法，重新拟合 Asian 目标 `price/S`，输入为 K/S、T、r、q、v0、theta、kappa、xi、rho。固定观察次数 | 隔离训练、测试及压力组合。同一合约的多次随机种子留在同组。仅在训练集拟合变换 |
| 成对比较 | 同一组独立标签上比较 Production MC 和 HGB。分别记录特征生成、推理、MC 及训练标签成本 | 输出 MAE、1/5/10/20 bps 条数、参考不确定性、P95、超时数。用误差对延迟散点图标记测试与压力样本 |

[W17 Asian 第 3–4 格](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/W17_Asian_Adaptive_MC.ipynb) 的固定路径和自适应最终模拟均使用 `seed + 1000000`。建立独立评估时，分别派生训练标签、测试参考和生产 MC 随机流，保留 seed 和合约 ID。若每次测试的参考误差已大于 5 bps，可先报告当前误差与成本的可辨别区间，再决定是否投入更多路径。

## 6. 交付、环境与基本安全

**版本与范围。** main 可见 33 个提交、1 个分支，Release 列表为空。当前快照有 1 个 Python 模块，未见自动测试目录、CI 工作流、环境锁文件、启动脚本、Streamlit 入口或独立 API 服务。6 个 HTML 文件为周报。桌面同名项目也未找到界面入口。当前 `chooser_option` 环境观测到 Python 3.12.15、NumPy 2.5.4、SciPy 1.18.1、pandas 3.0.6、scikit-learn 1.9.1、QuantLib 1.44，未检测到 Streamlit。该清单描述检查时的本机环境，训练时依赖以当期记录为准。

**静态检查。** 对当前 95 个 Notebook、Python、Markdown、CSV 文件和另外 40 个历史 Notebook/Python/Markdown 版本检查常见明文凭据模式，并核对提交文件清单。规则没有命中。范围限于可见文本和匹配规则。模型二进制未反序列化，未进行在线依赖漏洞扫描或网络服务测试。

| 文件或入口 | 建议 | 验收例子 |
|---|---|---|
| [W01 数据模块](https://github.com/Siennc232/Deliverables-Documentation-for-Intern/blob/8c94c8a2f3e3a95df5a59d1970d29c9e2427c1ef/Chooser_Option_Research/03_Code/src/W01_data_extraction.py) | 继续使用 `FRED_API_KEY` 和 `ALPHAVANTAGE_API_KEY` 环境变量。增加忽略规则，隐藏请求 URL 的密钥字段 | 缺密钥时离线示例可运行，网络请求失败日志不含任何密钥值 |
| W15 输入与资源 | 显式检查参数，限定观察次数、模拟路径与总工作量。将 pilot、规划、正式计算都计入预算 | 拒绝 NaN、负期限、无效相关性、不匹配步数和超预算请求。拒绝发生在分配数组之前 |
| W08、W11–13 模型 | 只从受控目录加载受信的模型，核对清单、特征顺序、版本和摘要 | 未列入清单或版本异常时停止加载，界面不接收模型路径或任意文件 |
| 界面与服务 | 先核对是否另有前端分支。首个界面只接一个明确的报价入口，显示方法、时间、状态及精度来源 | 先验证本地单笔和异常提示。若外部开放，增加认证、限流、HTTPS、请求上限及日志脱敏 |
| 自动交付 | 先锁运行时，研究依赖分开。提供单命令安装、离线测试、启动和版本回退说明 | 在干净目录复制安装，记录安装、测试、首笔报价及结束进程的结果。按实际存储敏感性决定是否增加加密 |

参考 [Python assert 语义](https://docs.python.org/3/reference/simple_stmts.html#the-assert-statement)、[scikit-learn 模型持久化](https://scikit-learn.org/stable/model_persistence.html)、[Streamlit 密钥管理](https://docs.streamlit.io/develop/concepts/connections/secrets-management)。生产输入检查建议显式抛出 ValueError，Notebook 的断言可继续用于研究回归。

## 7. 审查包与复现

`audit_w19.py` 只读 19 份结果 CSV，生成 43 组统计和 9,126 行比较明细。多种方法和诊断会重复使用同一合约。`audit_checks.py` 提供配置键、参数检查、离线判定及计时示例。`test_audit.py` 的 12 个测试覆盖计算口径、计时器行为与已保存结果。项目定价引擎、Asian ML、前端和部署的验收仍需独立运行。

在解压后的目录中运行下列命令。使用 Python 3.10+ 标准库。将 `DATA` 指向上述提交的 `02_Data/processed` 目录，输出目录应为项目外的新路径。

```bash
python3 -B -m unittest -v
DATA="/path/to/Chooser_Option_Research/02_Data/processed"
python3 -B audit_w19.py --data "$DATA" --out ../w19-replay
diff -qr results ../w19-replay
```

| 文件 | 用法 |
|---|---|
| `results/accuracy.csv`、`results/cases.csv` | 汇总和逐行复核。kind 区分价格差、半宽、网格变化、参数极限与最大值推断。空值代表该统计量缺少逐笔数据 |
| `results/W17_price_bands.csv`、`results/W18_reference_checks.csv` | 查找低价合约和参考价不稳案例。W18 表的 screen 字段为敏感性筛选 |
| `results/latency.csv`、`results/diagnostics.csv` | 按 scope 区分内核重复、场景分布、估计值。另列价格下界与回退样本 |
| `results/inputs.csv`、`repository_manifest.csv`、`notebook_inventory.csv` | 19 份输入摘要、153 个文件的 Git blob 标识、Notebook 函数和静态引用 |
| `acceptance_log.csv` | 记录原值、新值、实际验证结果和代码版本。待测值留空 |

