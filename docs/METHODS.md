# 设计与方法来源

[文档导航](README.md) · [七步离线练习](../examples/worked/checks.md) · [复测记录](../evals/integration-v22/REPORT.md) · [使用范围](../NOTICE.md)

截至 2026-12-13（北京时间）。下列链接记录这一版直接核对的方法段落、字段、官方示例或实现入口，**不表示把每本书、整个网站或每个上游脚本逐字读完、逐项复现**。投稿、会议、基金和机构政策以用户目标、稿型、阶段和核对当日正式页面为准。

## 哪些是借鉴，哪些随包分发

- [Research-Starter-Kit](https://github.com/LAMDA-NeSy/Research-Starter-Kit/tree/36ba390d153f5289308ec833e2b633c26b304a7b)：19 篇原创教程仍是学习路径的基础。[逐篇来源](../skills/research-starter-paper/references/sources.md)与本轮新增指南分开记录。
- [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills/tree/16c929d45e0f173009e6dc56c79e15058ce98060)：对照 25 个技能及共享入口的结构，按任务选读相关指引。借鉴按意图加载、正文和补充证据分层、单问与整稿分流、阶段化交付及验收思路。没有将其作为官方期刊规则、授权背书或额外 25 个已安装技能，也没有打包该仓库脚本。下载、专利申请、窄领域专用流程及外部平台连接不作等价移植承诺。
- [Academic Research Skills 3.24.5](https://github.com/Imbad0202/academic-research-skills/tree/945ab12a08a106dfe58a4233620371295ca59627)：随包保留进阶工作流与 35 模式，CC BY-NC 4.0，含非商业限制。[适配与署名](../skills/research-starter-paper/references/research-engine-notice.md)。
- [PPT Master 6.11.0](https://github.com/hugohe3/ppt-master/tree/f266a32917550b9adbeff692883c3068f8732c4a/skills/ppt-master)：科研演示制作、模板复用、原生改稿和图表检查；代码 MIT，素材另有条件。[分发说明](../skills/rsk-research-workflow/references/ppt-master-notices.md)。
- [Humanizer 4.0.0](https://github.com/blader/humanizer/tree/a32f24407364c74c812b43c15926d638bee1e072)：在已有 26 类线索上补强作者样例、当前文件与覆盖复核。论文润色不自行增加事实或改动证据强度。[MIT 归属](../skills/rsk-paper-writing/references/third-party-notices.md)。

## 问题如何变成操作

| 研究判断 | 查阅的方法 | 本版怎么用 |
| --- | --- | --- |
| 方案何时值得推进？ | [UKRI 申请建议](https://www.ukri.org/councils/esrc/guidance-for-applicants/how-to-write-a-good-application/)、[COS 预注册](https://www.cos.io/initiatives/prereg) | [方案卡](../skills/rsk-research-design/references/proposals.md)把基础、计划、约束、反例、退路分开；不把事后探索改成事前注册。 |
| 处理与日期能分开吗？ | NIST 的 [区组](https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm)与[因子设计](https://www.itl.nist.gov/div898/handbook/pri/section3/pri333.htm) | [检查脚本](../skills/rsk-research-design/scripts/design_check.py)列块内处理和连通分量；只是单区组主效应条件下的结构提示。 |
| 测试样本真的没见过吗？ | scikit-learn 的[预处理泄漏](https://scikit-learn.org/stable/common_pitfalls.html)和[交叉验证](https://scikit-learn.org/stable/modules/cross_validation.html) | 对象重叠可以查 ID；时间、近重复和先拟合再划分还要查过程。 |
| 人文和质性材料能证明什么？ | [美国历史学会](https://www.historians.org/resource/statement-on-standards-of-professional-conduct/)、[SRQR](https://www.equator-network.org/reporting-guidelines/srqr/)、[COREQ](https://www.equator-network.org/reporting-guidelines/coreq/) | 史料回到形成语境和版面；访谈记录考虑同意、研究者关系、分析路径与反例。报告指南不是评分表。 |
| 怎样让检索可以追溯？ | [PRISMA 2020](https://www.prisma-statement.org/prisma-2020)、[PRISMA-S](https://www.prisma-statement.org/prisma-search)、Cochrane [查找与选择研究](https://training.cochrane.org/handbook/current/chapter-04) | [检索与引证](../skills/rsk-literature/references/verification.md)记录平台、检索式、时间、范围、筛选依据和去重；普通调研不冒充系统综述。 |
| 多篇报告能直接合并吗？ | Cochrane [分析单位与效应量](https://training.cochrane.org/handbook/current/chapter-06)、[合并与异质性](https://training.cochrane.org/handbook/current/chapter-10) | 分开条目、报告和独立研究，确认共享样本、对照和终点；模型不能修复根本不可比的设计。 |
| 文献是否有变更？ | [Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/)、[关系字段](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/)、[Retraction Watch](https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/)、[Crossmark](https://www.crossref.org/services/crossmark/)、[OpenAlex 字段](https://help.openalex.org/data/works/attributes/) | 查询候选与状态；区分更正、撤回、撤稿、冲突与未查到。索引有共同来源；查到文献仍需核原句。 |
| 引用键是否有效？ | [bibtexparser](https://pypi.org/project/bibtexparser/)、[rispy](https://pypi.org/project/rispy/)、[pylatexenc](https://pylatexenc.readthedocs.io/en/latest/latexwalker/) | 用可选解析器核对显式文件、字面引用和 DOI 候选重复，脚本不执行宏、不改文献库。随包是依赖清单，不是二进制发行包。 |
| 怎么比较两个条件？ | [SciPy 独立样本](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_ind.html)、[配对样本](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ttest_rel.html)、[ASA 的 p 值声明](https://www.amstat.org/asa/files/pdfs/P-ValueStatement.pdf)、[多重检验](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html) | [统计与图注](../skills/rsk-experiments-figures/references/statistics-figures.md)先判独立单位，再定估计对象、方向、区间和模型。脚本仅两组单终点，不自动决定多重校正。 |
| 派生曲线和图是否可信？ | [NumPy 梯度](https://numpy.org/doc/stable/reference/generated/numpy.gradient.html)、[作图原则](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)、[Matplotlib 色图](https://matplotlib.org/stable/users/explain/colors/colormaps.html)、[W3C 复杂图说明](https://www.w3.org/WAI/tutorials/images/complex/) | 记录原坐标、单位与变换；数值导数不是原生仪器导出。形状辅助颜色，另附图注与可读数值。 |
| 如何写作和交付？ | [论文结构](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619)及[更正通知](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005830)、[PNAS 稿型](https://www.pnas.org/author-center/submitting-your-manuscript)、PLOS ONE [投稿](https://journals.plos.org/plosone/s/submission-guidelines)与[图件](https://journals.plos.org/plosone/s/figures) | [交稿检查](../skills/rsk-paper-writing/references/manuscript-delivery.md)用证据反查题名摘要，区分稿型、首投、返修和校样。示例不构成通用模板。 |
| 文档原生结构是否保留？ | Microsoft [Word 部件](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document)、[域代码](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.fieldcode?view=openxml-3.0.1)、[PPTX 部件](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document) | 对比所选对象和关系的内容指纹，另核语义与实际渲染，不把文件可打开视为版面验收。 |
| 审稿人与作者分别做什么？ | [PLOS 同行评审](https://plos.org/resource/how-to-write-a-peer-review/)、[逐条回复](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005730) | [意见核对](../skills/rsk-rebuttal/references/decision-review.md)拆成子问，区分解释、行动与计划，对照旧稿核查修改。 |
| 谁负责和披露？ | [CRediT 角色](https://credit.niso.org/contributor-roles-defined/)、ICMJE 的 [作者 AI 使用](https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html)和[审稿保密](https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-reviewers.html) | 不从贡献标签推定作者顺序。受托审稿先检查相应政策，不因一般写作授权就把保密稿传给其他服务。 |
| 材料公开与结果复现一样吗？ | [FAIR](https://www.go-fair.org/fair-principles/)、[DataCite 4.6](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/)、[PLOS ONE 数据政策](https://journals.plos.org/plosone/s/data-availability)、[The Turing Way 术语](https://book.the-turing-way.org/reproducible-research/overview/overview-definitions/) | [共享声明](../skills/rsk-research-workflow/references/records-sharing.md)分开预留、可访问、受控、材料完整和结果复跑。写清核验到哪一步。 |
| 怎样交接并讲清自己的工作？ | [实验记录](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004385)、[可复现计算](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003285)、[口头报告](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.0030077) | [跨文件追踪](../skills/research-starter-paper/references/delivery-map.md)沿明确依赖回查，汇报按听众和时间取舍；[演练](../skills/rsk-research-workflow/references/rehearsal.md)一次一问。 |

本页归纳的是使用选择与限制。具体脚本、样例、错误状态、字段和检查阈值由本项目设计；方法资料未为这些实现结果背书。
