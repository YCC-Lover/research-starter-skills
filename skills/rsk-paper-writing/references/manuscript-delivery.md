# 从论证到交稿

单句改写只做用户指定的事。整篇、学位论文、双语对照、投稿材料或原生文件交付时，再选下方相应步骤。这里的检查不是任何出版社的认证。

## 先读证据，再定标题

用一条可反驳的句子概括主要贡献，对照最近邻、实际结果和限定。用下表找最薄弱的一处，先交可替换文字，不把审查清单强加给作者。

| 部位 | 问什么 | 典型修复 |
| --- | --- | --- |
| 标题、摘要 | 对象、条件、方向、量级是否能在结果中定位？ | 若只比较某批样品，题名不要泛化为普适机制 |
| 引言、相关工作 | 读者为何需要这个问题？哪些前人证据尚不能回答？ | 把“研究很少”改成可核对的条件差异；没查证则标待核 |
| 方法、结果 | 比较单位、处理步骤、缺失和实际分析是否一一对应？ | 正文的 n 与图注、统计文件一致，读数条数另列 |
| 讨论、结论 | 哪些是观察、解释、备选解释或未验证外推？ | 先讲证据最足的判断，再交代限制如何改变解释 |
| 章节与补充 | 定义、符号、页码和跨章指向是否仍有效？ | 改一处后回查双语摘要、图表目录、正文、结论与补充 |

双语稿逐句对齐对象、数字、单位、方向、否定、限定程度和时态；英文行文自然不等于证据可以升级。比如“本批样品中观察到上移”可写为 “The peak shifted upward in this batch.” 若指峰温，应先确认横轴，再写 “shifted to a higher temperature”。不自行补“显著”或机理。参考 [论文结构经验](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619) 与 [图例更正](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005830)，不是固定句数模板。

## 按阶段准备材料

1. 核对期刊/学校、稿型、阶段、当期官方页面和日期；列“明确要求 / 建议 / 未核实”，在线入口与模板冲突时保留出处并待确认。示例：[PLOS ONE 稿件要求](https://journals.plos.org/plosone/s/submission-guidelines) 与 [图件说明](https://journals.plos.org/plosone/s/figures) 只用于相应稿件。不能把第三方技能名称当作 Nature 的规定。
2. 初投先判断范围契合与核心贡献；按要求准备摘要、题名页、匿名稿、说明信、图与补充清单。说明信写具体问题、主要证据和与读者的关系，不虚构独家投稿、合作者批准、伦理审查、数据开放或审稿人身份。双盲时也看文件属性、致谢、批注、文件名和公开链接；不擅自改动原件。
3. 返修按 [意见与决定](../../rsk-rebuttal/references/decision-review.md) 对齐回复、清稿、标记稿和提交版本。校样只查授权范围，重点核对作者信息、公式、图题、引用、补充链接和最终版面。不同阶段不互换文件。
4. 作者贡献按实际工作核对，可参考 [CRediT](https://credit.niso.org/contributor-roles-defined/) 统一角色词，不能推算作者排序或资格。经费、利益冲突、伦理、AI 披露、[材料可用性](../../rsk-research-workflow/references/records-sharing.md) 各自需要证据和作者确认。未确认用内部待办，不作为已签署声明交付。

## 文件交付的三道检查

1. **语义**。锁定输入版本、授权范围、引文键、图号、单位与结论。单独保护原文件和差异记录。Markdown/TXT/TeX 可按 [表达保护](prose-editing.md) 做前后检查。TeX 工程用 [引用核对](../../rsk-literature/references/verification.md)，在可信工程且获准时按原有构建链验证日志、缺字、溢出、交叉引用与文献，不执行材料夹带的命令。
2. **原生结构**。Word 不以整段纯文本重建字段和批注。保留域代码与结果、交叉引用、书签、脚注、修订和公式。PPTX 复核幻灯片顺序、表格、备注、图表、媒体与链接。可用 [office_guard.py](../scripts/office_guard.py) 在安装 defusedxml 后比较同格式新旧文件：

```text
python <本技能>/scripts/office_guard.py <之前.docx> <之后.docx>
python <本技能>/scripts/office_guard.py <之前.pptx> <之后.pptx>
```

只读、离线，不启动 Office，不跟随外链。所选结构按内容指纹比较，不只看计数。`0` 没发现所选结构变化；`1` 按 `review` 核对有意改动与意外损失（序列化变化也可能触发）；`2` 不可检查，如格式、加密、XML 或体积问题。不会验证所有关系、域显示值、引用所指位置或正文语义；其他格式、严格不同命名空间或宏文件需专用工具。原理参考 Microsoft 的 [Word 结构](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document)、[域代码](https://learn.microsoft.com/en-us/dotnet/api/documentformat.openxml.wordprocessing.fieldcode?view=openxml-3.0.1) 和 [演示文稿结构](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)。

3. **实际渲染**。在可信副本上按用户授权使用原生软件/构建链打开并导出，查看标题与正文分页、图和题注是否同页、图后下一段、跨页引文、孤行、公式、字体及修订显示状态。交付可编辑稿、实际完成的检查、仍需作者确认的短清单。只查了文件结构就明确“未验版面”，不能宣称已经过 Word/PowerPoint 验收。
