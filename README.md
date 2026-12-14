# Research Starter Skills

**从导师给的一句话，到第一次能讲清楚自己研究的组会。**

[![技能校验状态](https://github.com/YCC-Lover/research-starter-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/YCC-Lover/research-starter-skills/actions/workflows/validate.yml) [![最新版本](https://img.shields.io/github/v/release/YCC-Lover/research-starter-skills?label=release&color=087F8C)](https://github.com/YCC-Lover/research-starter-skills/releases/latest)

刚进课题组，导师给了方向，接下来的路却要自己摸索？你可以先读 [Research-Starter-Kit 的对应教程](docs/LEARNING_PATH.md)，再把手边的一条笔记、一张图或一段草稿交给 Codex。没有论文、没有数据，也能先把方向缩成一个值得讨论的问题。

**[下载安装](#quick-start) · [试一个例子](examples/worked/checks.md) · [查看实物](#deliverables) · [使用指南](docs/README.md) · [来源](#credits) · [English](README_EN.md)**

**科研地图**　[简体中文](docs/atlas/zh.md) · [English](docs/atlas/en.md) · [日本語](docs/atlas/ja.md) · [한국어](docs/atlas/ko.md) · [Español](docs/atlas/es.md) · [Français](docs/atlas/fr.md)

[![科研地图：一本立体书串起研究设计、文献阅读、实验与图表、论文写作、审稿回复和科研交流，点击查看中文提问示例](docs/images/atlas-zh.png)](docs/atlas/zh.md)

[看图选任务](docs/atlas/zh.md) · [下载六语交互版（主分支源码）](https://github.com/YCC-Lover/research-starter-skills/archive/refs/heads/main.zip)，解压后打开 `docs/atlas/index.html`。可点场景、切换语言、复制提问，不用安装依赖。

> **可以直接这样问**<br>
> 使用 $research-starter-paper。导师让我研究研一新生怎么适应课题组。我没有正式访谈材料，下周就要组会，先帮我想一个能请教导师的问题。
>
> **本轮合成练习中的回答节选**<br>
> 新生在组会上有疑问时，是怎么决定要不要当场提问的？<br>
> [查看完整输入、答复与保存记录](evals/integration-v22/REPORT.md)

## 先解决手边的问题

| 我卡在这里 | 交给 Codex 的一件材料 | 可以先拿到 |
| --- | --- | --- |
| 不知道如何选题 | 导师原话、可用条件 | [能带去组会的问题卡](docs/BEGINNER.md)和最小验证方案 |
| 文献很多，读完写不成综述 | 两条摘要或一个读不懂的图 | [分歧对照与原文定位](skills/rsk-literature/references/verification.md)，分清版本和证据强弱 |
| 处理后有五个读数，n 就是 5 吗？ | 原始表和复测说明 | [按单位配对的图、差值与图注](examples/worked/checks.md) |
| 写出来像模板，改完又不像我 | 一段初稿，自己的样例可选 | [保留作者语气的改稿](skills/rsk-paper-writing/references/prose-editing.md)，保护数字、引文与不确定性 |
| 返修后怕漏答或写过头 | 意见、当前稿和实际进度 | [逐点回复与新旧稿核对](skills/rsk-rebuttal/references/decision-review.md) |
| 明天就要汇报或参会 | 笔记、时长或旧版 PPT | [可编辑汇报](examples/research-presentation/README.md)、讲稿、逐问演练和[会议准备](skills/rsk-research-workflow/references/conferences.md) |

**v2.2.0 新增**：分组混杂与数据泄漏检查、文献库与引用键核对、两组分析与科学作图、原生文档保护、返修定位、数据与代码可用性检查。原始表格发生变化时，可沿已登记的关系定位要重查的图、结论和回复。[本版变化](CHANGELOG.md) · [设计与专业依据](docs/METHODS.md)

<a name="quick-start"></a>

## 三步开始

**1. 下载。** 在 [最新正式版](https://github.com/YCC-Lover/research-starter-skills/releases/latest) 的 Assets 里选择 `research-starter-skills-v<版本>.zip`，解压后进入含 `catalog.json` 的目录。需要 Python 3.10 或更新版本。

**2. 先试，再安装。** 第一条命令只读公开练习，不需要 Codex、API 密钥、第三方包或私人论文。第二条把 7 个同级技能装到 `$CODEX_HOME/skills`，默认 `~/.codex/skills`。

~~~text
python scripts/try_examples.py
python scripts/install_skills.py
~~~

**3. 新开 Codex 对话。** 在自己的项目中输入：

~~~text
使用 $research-starter-paper。
我刚进组，导师让我研究【方向】，下周要组会。
先帮我做一份能拿去讨论的问题卡。
~~~

想下次接着做，加一句“请在这个项目目录保存进度”。只想听建议就说“只读检查，不修改文件”。不必先填表、学命令或记住六个模块。

<details>
<summary>已经安装过？先核对，再带备份更新</summary>

下载新版后，在新版目录运行：

~~~text
python scripts/install_skills.py --check
python scripts/install_skills.py --doctor
~~~

若 `local_changes_since_install` 列出改动，先比较并保留自定义内容。将下方占位符换成与源码、安装位置分开的备份目录：

~~~text
python scripts/install_skills.py --update --backup-dir <备份目录>
python scripts/install_skills.py --check
~~~

不自动删除多余文件。使用 Git 获取源码、安装可选分析环境或排查入口未出现，见 [安装与诊断](docs/INSTALLATION.md)。

</details>

[19 个现成请求](examples/README.md) · [七套教学任务](examples/worked/README.md) · [从原教程自学](docs/LEARNING_PATH.md)

<a name="deliverables"></a>

## 从数据看到交付

### 九条读数，四对样本

同一单位测量两次，不会变成两个独立样本。这个合成例子中，先对技术复测取均值，再按 ID 匹配：平均变化为 **+1 个百分点**，95% 置信区间跨过零，仍不能确定变化方向。下图直接由包内脚本生成，短横线表示组均值。

[![合成教学图：四对单位三升一降，平均值从 25.5% 到 26.5%](docs/images/paired-units.png)](examples/worked/checks.md)

[原始 CSV](examples/worked/paired.csv) · [逐行计算、图注和复做方法](examples/worked/checks.md) · [更多预览](examples/SHOWCASE.md)

### 从笔记到可编辑汇报

下面是 v2.1.0 四页合成教学汇报的实际 PowerPoint 渲染，展示其中的原生图表与表格。可以下载 PPTX，直接查看数据编辑、公式和讲稿。

[![合成科研汇报的实际 PowerPoint 渲染：三个条件在两个温度点的原生图表与数值表格，不是真实实验](docs/images/presentation-native.png)](https://github.com/YCC-Lover/research-starter-skills/releases/download/v2.1.0/research-presentation-demo-v2.1.0.pptx)

**[下载可编辑示例 PPTX](https://github.com/YCC-Lover/research-starter-skills/releases/download/v2.1.0/research-presentation-demo-v2.1.0.pptx) · [查看输入与复做](examples/research-presentation/README.md) · [查看验收记录](evals/presentations-v21/REPORT.md)**

这份文件包含原生 Chart、Table、嵌入工作簿、OMML 公式和四页讲稿；另已验证只改封面时，其余三页及母版、布局、讲稿共 15 个部件字节不变。材料均为合成教学设定，不代表真实科研结果。[预览来源](docs/images/presentation-native.source.md)

## 一个总入口，六个专业模块

![Research Starter Skills：科研总入口按任务协调六个模块，并保留证据边界](docs/images/workflow-product.png)

这张原版详图展示模块间的关系。两幅概念图的插画由 GPT Image 生成，图表仅为示意。[新版设计与提示词](docs/images/research-atlas.prompt.md) · [原版说明](docs/images/workflow-product.prompt.md) · [更多展示场景](examples/SHOWCASE.md)

用 [`$research-starter-paper`](skills/research-starter-paper/SKILL.md) 开始，按任务选择模块。明确自己需要什么时，也可以直接点名：

- [`$rsk-research-design`](skills/rsk-research-design/SKILL.md) 选题、开题、项目申请、对照与替代解释。
- [`$rsk-literature`](skills/rsk-literature/SKILL.md) 检索、精读图表与公式、证据综合、DOI 与更正撤稿、BibTeX/RIS。
- [`$rsk-experiments-figures`](skills/rsk-experiments-figures/SKILL.md) 配对与独立组、统计报告、TG/DTG、表征和科研图表。
- [`$rsk-paper-writing`](skills/rsk-paper-writing/SKILL.md) 章节论证、学位论文、自然润色、作者语气与交稿检查。
- [`$rsk-rebuttal`](skills/rsk-rebuttal/SKILL.md) 模拟评审、逐条回复、修改定位和复审。
- [`$rsk-research-workflow`](skills/rsk-research-workflow/SKILL.md) 研究日志、数据与代码声明、模板改稿、问答与参会。

## 进阶工作与使用边界

35 种进阶模式按需加载。普通写作不必安装作图或演示依赖；统计推断、文献库解析、Office 和联网核验取决于[当前环境及授权](docs/INSTALLATION.md)。

<details>
<summary>查看进阶能力与执行条件</summary>

| 当前任务 | 可用流程 |
| --- | --- |
| 把方向变成研究问题 | Socratic 提问、深度调研、WHY/HOW/WHAT 对照与事实核查 |
| 开展系统综述 | 协议、去重、试筛、独立筛选、冲突裁决与可追溯导出 |
| 从材料组织论文 | 分步规划、大纲、全文、摘要、综述章节与引用核验 |
| 检查和修改稿件 | 多视角审稿、方法专项、修改辅导、作者决定与复审 |
| 衔接多个研究阶段 | 材料护照、检查点、证据记录、AI 使用披露与投稿包检查 |

独立筛选和多视角审稿需要实际独立上下文；联网、文件转换及外部服务依赖当前环境。科研汇报按需选择新建、原稿保留编辑、模板、美化或截图重建路线。只要提纲和问答时不启动制稿。

[研究模式](skills/research-starter-paper/references/advanced-research.md) · [研究工具](skills/research-starter-paper/references/runtime-helpers.md) · [演示制作](skills/rsk-research-workflow/references/presentations.md) · [演示依赖与边界](skills/rsk-research-workflow/references/presentation-tools.md)

</details>

**哪些结果可以查？** [本轮合成任务](evals/integration-v22/REPORT.md)记录了首轮未通过项、改进后的复测、实际产物和仍有的重复追问。[工程验收](docs/PROJECT_AUDIT.md)区分内容校验、脚本执行和原生渲染。小规模测试不保证节时、科研结论正确、AI 检测结果或录用。

**哪些材料可以用？** 只使用有权处理的内容。联网前确认允许外发的查询范围；未发表论文、访谈和受托审稿遵守团队、机构与期刊规则。公开项目不包含你的本地论文或研究进度。跨对话依靠[授权目录中的进度文件](docs/BEGINNER.md#进度由代理保存)，不是后台监控。

<a name="credits"></a>

## 来源与致谢

科研方法源于 [LAMDA-NeSy/Research-Starter-Kit](https://github.com/LAMDA-NeSy/Research-Starter-Kit) 的全部 19 篇教程。感谢郭兰哲老师及陈煜旸、葛凌岳、张逸凯等同学的整理与分享。YCC-Lover 负责本仓库的独立提炼、Codex 适配与扩展维护。

本轮参考 [nature-skills 的设计及专业资料](docs/METHODS.md)，独立实现科研核对工具。进阶研究资源按 CC BY-NC 4.0 使用，包含非商业限制；自然表达和演示资源另有来源及适用范围。本仓库未为全部内容追加统一许可。[逐篇来源](skills/research-starter-paper/references/sources.md) · [归属与使用范围](NOTICE.md) · [引用信息](CITATION.cff) · [版本记录](CHANGELOG.md)

## 一起让科研起步更容易

同机同一用户目录下可由不同 Codex 账号继续使用；换机器后重新安装。公开仓库可以 clone 或 fork，写入由相应 GitHub 权限控制。

觉得有帮助，欢迎 Star 收藏；也欢迎在 [Issues](https://github.com/YCC-Lover/research-starter-skills/issues) 分享脱敏后的具体场景，或通过 Pull Request 补充可复核的示例。[贡献指南](CONTRIBUTING.md)
