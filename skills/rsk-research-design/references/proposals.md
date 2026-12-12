# 开题、方法与最小验证

用户只问“做哪个”就先推荐一项，并给能改变推荐的条件。写申请书时，先取当年正式指南和实际字数，把已完成基础、拟开展工作与依赖条件分别填回相应栏目；没有资助要求不套特定基金模板。参考 [UKRI 的申请建议](https://www.ukri.org/councils/esrc/guidance-for-applicants/how-to-write-a-good-application/)，不据此判断其他项目资格。

## 一页能讨论的方案

按需要填，不要求用户先填。每项目标都能单独解释，即使首个假设不成立，后续目标也应有可行出口。

1. **问题与价值**：谁要做什么判断？最近邻证据在哪些对象、时间窗或条件下还不能回答？没有检索时称“待查缺口”，不声称首次。
2. **可反驳的解释**：给出主解释和最强竞争解释，写各自的可观察预期，找两者会产生不同预测的一个对照。若结果如何都能解释，就缩小问题。
3. **设计与判断**：谁独立接受条件、谁被测、谁被分析？比较谁减谁，主要终点、单位、时点、纳排与缺失处理如何定义？写清如何区分有意义差异、不确定和不能比较。样本规模按可辩护的目标、方差来源与资源论证；没有依据不给万能样本数。
4. **可行性与退路**：每项列已具备的资料/许可、仍需取得的资源、最早能判断的信号、成本、停止或改道条件、输出物。不可获得的数据不能当成当前就能使用的条件。
5. **时间边界**：明确何时见过数据、何时定假设与分析。已看数据的探索不改名为预注册；需要确认时给未来独立验证方案。区分草案、已登记版本与偏离说明，参见 [COS](https://www.cos.io/initiatives/prereg)。

**教学例**：对照都在周一、处理都在周五。即使每组样品很多，也不能从这张表分开“处理”和“日期”。先问能否同一天安排两种条件并在块内随机分配独立单位；若不能，优先找到能形成重叠的批次或收窄为描述性比较。多读同一个样品不能解决日期混杂。可参考 [NIST 区组设计](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm) 与 [因子设计](https://www.itl.nist.gov/div898/handbook/pri/section3/pri333.htm)。

## 不同学科的反证

- 历史/文本：缩小到明确时期、材料群与可追溯版本。列来源形成背景、保存与选择偏倚、反例或沉默可能有的其他解释。缺少记录不自动证明事件不存在。参见 [AHA](https://www.historians.org/resource/statement-on-standards-of-professional-conduct/)。
- 访谈/质性：说明为什么接触这些参与者、研究者与对象关系、记录同意、匿名化、反身性、分析路径、偏离主题的案例。按研究传统说明资料充分性；不要用频次替代意义。参考 [SRQR](https://www.equator-network.org/reporting-guidelines/srqr/)；[COREQ](https://www.equator-network.org/reporting-guidelines/coreq/) 适用于访谈和焦点小组，二者是报告参考，不是质量分数。
- 预测任务：说明部署时能看到什么、谁可能重复出现、未来信息在哪一步进入。按应用选择分组或时间外推，拟合预处理、筛选特征、调参和估计性能要分开。参见 [scikit-learn 常见问题](https://scikit-learn.org/stable/common_pitfalls.html) 与 [交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html)。

## 已有分配表时

[design_check.py](../scripts/design_check.py) 仅用标准库，读 UTF-8 CSV，按明确 ID 检查，不能从行号猜独立性。使用匿名稳定 ID，输出含重叠 ID，不外发。

```text
python <本技能>/scripts/design_check.py allocation <分配表.csv>
python <本技能>/scripts/design_check.py split <拆分表.csv>
```

- `unit_id,condition,block`：每独立单位一行，单个区组因素。先看各块与处理的计数，再看连通分量；不同分量之间不能在仅含处理与固定区组主效应的加性模型下分离相应对比。不完整区组可经其他处理连通，不能把提示直接等同完全混杂。多层、交互、交叉和重复测量需单独设计。
- `unit_id,split`：每条记录一行，分区 `train/validation/test`。组内可重复，跨区列出共用对象。独立评估需按真实抽样单位及业务目标复核；每折分别查。它不识别换 ID 的近重复、时间穿越和预处理泄漏。
- `0` 无所列异常；`1` 需核查分组或单单位；`2` 表格无效。只交付具体受影响对比和最小修改，不能把检查通过当作随机性、独立性或统计功效的证明。
