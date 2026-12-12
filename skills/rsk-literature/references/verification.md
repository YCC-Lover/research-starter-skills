# 从检索结果到一句能引用的话

先判断要解决哪一层。查到题录、核对版本、读到原文、支持某句话、独立复现是五件不同的事。

## 精读一个问题

1. 用户只问一张图或一个等式，先答该处。对图读面板、轴与变换、颜色/符号、分母、误差定义、样本与对照，再回到图注、方法和补充材料核查。没有图例时指明哪一层无法判读。
2. 公式说明任务、变量与量纲、前提、输入到输出的一步推理，再给一个边界或反例。作者原式、自己推导、教学代入明确分开；不能把从图估读的值写成原始数据。双语请求用同一定位对齐术语、否定、比较对象和语气，先解决用户困惑，不附带整篇翻译。
3. 文献支持检查：把稿件句子拆成对象、条件、方向、幅度和解释。逐项标注**支持、仅部分支持、相反、未涉及、未读到**，附版本、原文位置、自己的转述和最小改句。不能因一篇文献提过某术语就把它当作因果依据。
4. 只持有摘要就基于摘要作受限判断。全文获取优先出版方、仓储、作者合法提供的版本或用户有权访问的机构渠道。登录、权限、禁用下载或无法解析时停在可读范围；不要索要密码、批量爬取或外发私有材料。

## 多篇研究先定单位

- 找论文：保留数据库/平台、检索日期、完整检索式、限制、命中与实际导出数、回溯与前向追索、去重方法。试用一篇已知文献检查漏检；检索未命中不是不存在。常规调研提供少量优先读的理由；系统综述改用 [协议与筛选](advanced-literature.md)。
- 分开 **记录**（一次索引导出）、**报告**（预印本、正式版、补充、更正等）与**研究**（样本/项目）。确认作者、时期、登记号、样本和终点再合并同源报告，保持关联与冲突。不能把更正、再分析、多时间点、共用对照当独立样本。参见 [PRISMA-S](https://www.prisma-statement.org/prisma-search)、[Cochrane 检索与选择](https://training.cochrane.org/handbook/current/chapter-04) 和 [分析单位](https://training.cochrane.org/handbook/current/chapter-06)。
- 同一研究存在多个版本时，按实际引用版本给出可定位依据。更正要查具体影响，不把更正通知和撤稿等同。例如 [结构文章](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005619) 的 [更正通知](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1005830) 涉及图 1 图例，不能把两个 DOI 算成两项独立验证。

## 可选：离线文献库核对

[工具](../scripts/library_audit.py) 读取显式列出的 UTF-8 文件，依赖 [三个解析器](../assets/requirements-library.txt)。没有包时只人工核对实际覆盖的条目，不擅自安装。只读，不写 Zotero 数据库、不重编号。

```text
python <本技能>/scripts/library_audit.py <导出.bib> --tex <第一章.tex> <第二章.tex>
python <本技能>/scripts/library_audit.py <导出.ris>
```

按文件参数顺序和行定位。先解决解析失败、重复键，再复核疑似同 DOI、缺标题或正文缺键。RIS 的记录号不是 citation key。只支持常见字面引文，宏生成键、通配、跨文件包含、自定义命令、可选参数内嵌引用和编译条件需单独复核；不运行 TeX 或跟随包含。未发现引用不能作为删除条目的依据。

## 可选：在线查题录、版本与风险

[literature_check.py](../scripts/literature_check.py) 默认离线。只读预览实际外发字段；批次每行首字段为 DOI 或 doi.org 链接，后方空白隔开的注释不发出。DOI 列表本身也可能暴露研究意图。仅在确认查询范围可以外发后启用在线开关，不能把论文原文、私有标识或敏感检索式当公开查询。

```text
python <本技能>/scripts/literature_check.py search "<公开关键词>" --limit 5
python <本技能>/scripts/literature_check.py search "<已获准的公开关键词>" --limit 5 --allow-public-query
python <本技能>/scripts/literature_check.py doi <明确的清单.txt>
python <本技能>/scripts/literature_check.py doi <同一清单.txt> --allow-doi-network-for-sha256 <预览的input_sha256>
```

搜索只取 [Crossref](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) 1 至 20 条候选，排名不是相关性判决；按 [关系元数据](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/) 复核版本。清单每次限 1 至 25 个不同 DOI，逐个查 Crossref 与 [OpenAlex](https://help.openalex.org/data/works/attributes/)。两家可能共享上游，不能算两次独立确认。索引没有记录、限流、超时、标志缺失或题名有冲突，都不视为排除风险。`is_pulled` 含撤回/移除等，不能直接改称撤稿。回到 [Crossmark](https://www.crossref.org/services/crossmark/)、出版方及通知原文确认内容和时间，标出依赖的主张。没有撤稿标志也不证明可靠。禁止为了重试绕过访问限制。

两工具：`0` 仅本次检查无上述提示（预览不代表联网）；`1` 有可读结果需复核，可能只是更正/版本；`2` 输入或依赖问题。报告时间、服务覆盖、来源定位及哪些判断仍未完成，不要把 JSON 当成最终文献综述。
