# 一份数据，从 9 条读数到一段可信的结果

[首页](../../README.md) · [安装与可选依赖](../../docs/INSTALLATION.md) · [方法依据](../../docs/METHODS.md) · [完整任务](README.md)

下面的测量、稿件、审稿意见和访问表都是**合成练习**。文献示例使用真实的公开文章及其更正，刻意加了一条重复导入和一个缺失引用键。不是私人研究数据，也不是模型对照试验。

## 只用一句话开始

在 Codex 附上 [paired.csv](paired.csv)，说：

> 使用 $rsk-experiments-figures。这是同一批单位处理前后的保留率，U1 处理后的 a、b 是同一样品的技术复测，允许取平均。先告诉我样本量，再按 ID 配对，画图并写一段结果。请标出不能下的结论。

**最容易错的地方**：处理前有 4 行，处理后有 5 行，但不是 5 个不同样品。U1 在处理后的两次读数 21% 和 23% 先取平均，得到 22%。每个单位在每个条件只占一份权重。

| 单位 | 处理前 | 处理后 | 后减前，百分点 |
| --- | ---: | ---: | ---: |
| U1 | 20% | 22% | +2 |
| U2 | 24% | 25% | +1 |
| U3 | 30% | 33% | +3 |
| U4 | 28% | 26% | −2 |
| 平均 | 25.5% | 26.5% | +1 |

![四个合成单位按 ID 配对，三升一降，深色横线为各组均值](../../docs/images/paired-units.png)

**结果示例**：4 个单位中，3 个的保留率上升，1 个下降。平均配对差为 +1.00 个百分点。在配对 t 模型的教学假设下，差值的 95% 置信区间为 −2.44 至 4.44 个百分点。样本很少，变化的方向和大小仍不确定。

**图注示例**：点代表各单位在相应条件下的保留率，同一单位的技术复测先取平均。连线表示配对关系，短横线为组均值。区间见正文，图中没有误差条。图中样本及其测值均为教学构造。

## 用脚本复做

下面均从仓库根目录运行。命令是给想复核的人看的，普通使用者可以让 Codex 代做。写图时请把 `<新图.png>` 换成允许写入且不存在的全路径。生成图需要 Matplotlib，显式推断需要 SciPy。只算描述统计时省略 `--infer` 和绘图选项。

~~~text
python skills/rsk-experiments-figures/scripts/compare_groups.py examples/worked/paired.csv --groups before after --design paired --technical mean --infer --outcome Retention --plot <新图.png>
~~~

按 U1 至 U4 核对差值 `[2,1,3,-2]`；双侧配对 t(3) = 0.92582，p = 0.42283。演示不证明该模型适合真实项目。试着去掉 `--technical mean`：程序应退出 2，提醒确认复测，不能擅自平均。把组名顺序调换，差值和区间方向应反转，双侧 p 不变。图的实际字体与哈希可能随环境变化。[分析规则](../../skills/rsk-experiments-figures/references/statistics-figures.md)

## 异常也是正确的检查结果

下面各命令默认不联网、不改输入。这里有意保留问题，**退出 1 表示发现待核项**，请看 JSON 里的具体原因；退出 2 表示输入、前提或依赖有误。退出 0 也不代表研究结论正确。

### 分组能区分处理与批次吗？

~~~text
python skills/rsk-research-design/scripts/design_check.py allocation examples/worked/allocation.csv
python skills/rsk-research-design/scripts/design_check.py split examples/worked/splits.csv
~~~

[分组表](allocation.csv) 的对照全在周一、处理全在周五，两个效应分不开。[训练测试划分](splits.csv) 中 `device01` 跨区，`device02` 只是训练区内重复。工具不会替你重新划分。[开题与设计](../../skills/rsk-research-design/references/proposals.md)

### 两个 DOI，是两项独立研究吗？

~~~text
python skills/rsk-literature/scripts/library_audit.py examples/worked/sample.bib --tex examples/worked/sample.tex
python skills/rsk-literature/scripts/literature_check.py doi examples/worked/public-dois.txt
~~~

第一条使用 [三个可选解析器](../../requirements-library.txt)。[文献库](sample.bib) 中 TenRules 和 SecondExport 为同一 DOI 的候选重复；[正文](sample.tex) 第三行 MissingKey 缺条目，注释不算。第二条只预览 [清单](public-dois.txt)：三条记录规范化为两个 DOI，分别对应 [方法文章](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619) 和 [更正](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005830)。更正涉及图 1 图例。联网查状态须先确认能否传出这批 DOI；核对清单后按 [查询说明](../../skills/rsk-literature/references/verification.md) 执行。不能从题录判断某句话是否有依据。

### 数据改了，哪些地方要重查？

~~~text
python skills/research-starter-paper/scripts/research_trace.py examples/worked/trace.tsv
python skills/rsk-rebuttal/scripts/check_replies.py examples/worked/issues.tsv examples/worked/replies.tsv examples/worked/paired-note.md
python skills/rsk-research-workflow/scripts/check_access.py examples/worked/access.tsv
~~~

- [依赖表](trace.tsv) 把数据、分析、结果、图、摘要和回复连起来。首轮只有 `P1` 仍在计划。将本例另放到获准的练习目录，保留首轮 JSON，修改 CSV 的一个值后用 `--baseline <旧报告.json>` 对照。受影响的后续项会提示复核，脚本不会自动重写论文。[证据追踪](../../skills/research-starter-paper/references/delivery-map.md)
- [意见](issues.tsv) 与 [回复](replies.tsv) 里 R1a、R1b 可定位，R2 的独立重复还未做。再用同一份 [示例稿](paired-note.md) 作为 `--previous`，R1b 的“新增”句在旧版也能找到，需回查真实修改。[返修验收](../../skills/rsk-rebuttal/references/decision-review.md)
- [访问表](access.tsv) 中 S1 只是预留，不能写代码已公开。D1 是受控访问的演示记录，工具不访问链接、不证明资源真实存在。[研究记录](../../skills/rsk-research-workflow/references/records-sharing.md)

### 只改文字，会不会弄丢公式与引文？

~~~text
python skills/rsk-paper-writing/scripts/check_prose_edit.py <旧稿.md> <新稿.md> --strict
python skills/rsk-paper-writing/scripts/office_guard.py <旧稿.docx> <新稿.docx>
~~~

第一条适用 MD、TXT、TeX。即使数字没变，也可能错换比较条件。措辞提示需人工判断，例如“未证明因果”与“尚未证明因果关系”仍保留否定。第二条也可用于两个 PPTX，以内容指纹提示原生表格、域、批注、公式、备注和媒体等变化；不会启动 Office。结构、语义、版面分别核对。[原生文件验收](../../skills/rsk-paper-writing/references/manuscript-delivery.md)
