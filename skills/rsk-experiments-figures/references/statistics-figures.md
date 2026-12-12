# 从原始读数到结果、图注与可复核文件

先判断是**审查已有报告**还是**获准重算**。前者仅核对报告内可见的设计、n、参数与结论；后者先看数据字典、缺失及独立性。不能仅因有一张表就自动检验。

## 比较前先问清谁被比较

1. 确定研究单位、条件如何分配、实际观测单位、技术复测、受试者/样品/批次的嵌套与配对键。分别记录独立单位数、读数条数、完整配对数、排除原因和缺失。重复测量、多个视野、多个时间点、随机种子或采样帧未必是独立重复。分组与日期可能混杂时先看 [设计核查](../../rsk-research-design/references/proposals.md)。
2. 写明一个主要比较，例如“处理后减处理前，单位为百分点”。统一指标、方向、时间窗、检测下限与分母。百分比从 20% 到 22% 是增加 2 个百分点，相对增加 10%；基线为零时不算相对变化。
3. 可视检查原值、配对差、离群点与单位。排除需预先理由，报告保留/排除后的敏感性。极小样本无法靠正态性检验通过来保证模型适用。若单位或复测属性不清，给带条件的描述，并只追问能改变分析的一项。
4. 预先区分主要、次要和探索性问题。多终点、多时间点、嵌套/聚类、反复试阈值、删失、二分类、计数、重复测量超两时点、等效/非劣任务需专门设计。不能循环调用下方工具挑出最小 p。必要时说明检验族、调整依据、原始与调整结果；参见 [statsmodels 多重检验](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)。

## 两组单终点的局部工具

[compare_groups.py](../scripts/compare_groups.py) 使用 UTF-8 CSV，仅含 `group,unit_id,reading_id,value,unit`。匿名 ID 要稳定，每条读数在组内该单位下唯一；相同配对 ID 在两组各有记录。不同样品同名时回到记录本，不擅自改名。所有单位一致，数值有限。默认只描述，不推断、不写文件。

```text
python <本技能>/scripts/compare_groups.py <数据.csv> --groups before after --design paired
python <本技能>/scripts/compare_groups.py <数据.csv> --groups before after --design paired --technical mean --infer --plot <新图.svg> --outcome "Retention"
```

- 组名按参照、比较顺序，差为第二组减第一组。`independent` 不允许跨组共用 ID；`paired` 按 ID 对齐而非行号，不静默丢弃不完整对。重复默认拒绝。只有确认同单位同条件下为技术复测且均值合适，才用 `--technical mean`，先在单位内平均，各单位等权。不要把独立批次、不同时间点或浓度塞进复测。
- `--infer` 需要 [可选依赖](../assets/requirements-analysis.txt) 中的 SciPy。只在目标是均值差、抽样与误差条件合理时选择。独立两组用双侧 [Welch t](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html)，配对用双侧 [配对 t](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html)，关心的是独立单位间的配对差分布。输出 t、自由度、p、差值的 95% 置信区间及版本。无法估计、方差退化或数值异常时停止，不将失败改成零差或显著。不能单用 p 衡量大小、重要性或证明相同，参见 [ASA 声明](https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf)。
- 可选 `--plot` 需 Matplotlib，使用新的 PNG/SVG/PDF 路径。`--outcome` 填测量名，`--font` 可指定实际安装且覆盖所需字符的字体。字形缺失时换字体再验图；保留匿名输入、哈希、参数与图注。`files_written` 指结果文件，不代表工具库不会建立缓存。只读任务不传绘图参数。脚本退出 2 时先解决输入或运行时问题，不改原始表强行跑通。

**合成示例**：9 条读数，4 个单位；其中处理后同一单位两次复测，先取均值。4 个配对差为 2、1、3、−2 个百分点。可写：“4 个单位的平均配对差为 +1.00 个百分点，按配对 t 模型估计的 95% 置信区间为 −2.44 至 4.44 个百分点。样本少，差异的方向和大小仍不确定。” 这里已假定模型适用用于教学；没有理由声称“显著提高”“完全无效”或“机制得到证明”。

## 一幅图如何验收

- 逐面板给出要回答的问题、对应数据版本、变换和独立 n。连续分布优先显示点，配对按同一单位连接；高重叠说明点可能遮挡。误差条/带明确是 SD、SE、何种区间或其他，不能凭形状猜。多面板比较核对共同基准、色标、比例尺、裁剪和归一化。
- 图注能独立说明对象、条件、符号、单位、统计单位、汇总方式、检验和限制。图中只画均值横线时不要在图注声称画了区间。原始图片与示意图分开；不得用生成图补实验观察或移除不利区域。
- 实际导出后，按目标栏宽和最终背景检查刻度、字形、线宽、分辨率与裁切；用形状或线型辅助颜色，提供关键趋势、数值和限制的文字替代。核对统计输出、正文、图、图注和数据文件。参考 [图形设计](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)、[色图选择](https://matplotlib.org/stable/users/explain/colors/colormaps.html)、[复杂图描述](https://www.w3.org/WAI/tutorials/images/complex/)。期刊规格另查，不把固定 DPI 当成通用合格线。
