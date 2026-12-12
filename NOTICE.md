# 来源与发布范围

本仓库由 YCC-Lover 基于 Research-Starter-Kit 独立提炼并适配为 Codex 技能包。原项目提供科研入门方法与教程，本项目负责技能组织、适用性改写及后续维护；两者的内容来源分别标注。

原项目：[LAMDA-NeSy/Research-Starter-Kit](https://github.com/LAMDA-NeSy/Research-Starter-Kit)。README 介绍人为郭兰哲，致谢陈煜旸、葛凌岳、张逸凯等同学及相关外部资料。

提炼依据为上游固定提交 `36ba390d153f5289308ec833e2b633c26b304a7b` 的 README 和用户提供的全部 19 篇 Feishu 教程导出。每篇的原始入口、导出文件名、摘要位置与核对记录均保留在来源清单中。

公开内容包括独立概括、针对 Codex 的适用性说明、自行编写的维护脚本，以及单独注明许可的第三方适配。没有发布原教程 PDF、原文截图、品牌图标、飞书缓存、登录信息或用户的论文和实验数据。

v1.1.0 新增的图像、教学 CSV、场景材料、反馈模板和维护文档均为本仓库自行编写。图像的性质、创建者、生成脚本、数据来源和校验值见 [图像清单](docs/images/manifest.json)。演示数据是合成教学数据，审稿意见是虚构教学意见，示意输出不是模型运行记录，不归因于原作者。

新版产品示意图由本项目使用 Codex 内置 GPT-image 绘图能力生成，展示一个总入口与六个科研模块，不包含实测数据或上游配图。[生成说明与提示词](docs/images/workflow-product.prompt.md)及图像清单保留生成方式、用途、尺寸与校验值。

v1.2.0 的学习安排、跨学科检查、接续模板、引言练习、评测用例和评判由本仓库独立编写；方法论来源与原创补充分开标注。实际模型输出仅按对应评测记录归属，不把它们标为原作者文字或真实科研结果。没有新增或扩大原教程的阅读范围、转载许可或官方认可声明。

原文建议中，BibTeX、审稿沟通、旧版 Claude/macOS 命令、奖学金规则和参会数量目标均明确注明适用边界；这些改写是整理者的独立处理，不是假称作者逐字提出。

v1.3.0 的任务简报、决策比较、多文献综合、学位论文、材料表征、返修联动、演练指南、辅助脚本和任务包为本项目独立补充。教学摘录与引用键均为虚构，不作为真实论文或发表状态核验结果。外部方法文档仅按实际查看范围使用并保留链接，不改变上游 19 篇教程的来源或阅读记录。

v1.5.0 的逐步引导、自动进度工具及跨学科证据适配为本项目独立补充。自然表达指南中的第三方编辑能力单独记录来源、固定版本与完整 MIT 许可，见 [第三方说明](skills/rsk-paper-writing/references/third-party-notices.md)。该许可仅覆盖对应适配部分，不改变原教程或本项目其他内容的使用范围。

v2.0.0 的进阶研究资源整合自 Cheng-I Wu 的 [Academic Research Skills](https://github.com/Imbad0202/academic-research-skills)，固定提交 `3224a27a2571cefef0fddfd437004cb006f2b0cb`。对应工作流、契约、脚本及其适配按 CC BY-NC 4.0 分发，包含署名与非商业使用要求；完整许可、文件来源、平台改动及参考的 Codex 版本见 [研究资源说明](skills/research-starter-paper/references/research-engine-notice.md)。该部分许可独立适用，不替 Research-Starter-Kit 原教程或本项目其他内容授予许可。

上游固定版本没有 LICENSE/COPYING 文件。这里不声明原教程采用 MIT、Apache 或其他未被证实的许可，不授予对原教程全文及其他第三方作品的再分发权。README 致谢中的外部书籍和文章仅保留出处，未作为已阅读全文处理。

按维护者明确选择，本仓库目前不增加整体许可或原创代码与素材的新许可。公开可读、来源致谢与引用信息均不等于授予任意转载、商业使用或再许可权。需要这些用途时，应向相应权利人确认授权，而不是推断默认采用某个开源许可。

v2.1.0 的演示制作资源整合自 Hugo He 的 [PPT Master](https://github.com/hugohe3/ppt-master)，固定提交 `5e8856be0da8e6bc85c4aa28acc614478f7b7137`、skill 版本 6.8.0。原始代码与工作流的 MIT 许可、署名门，以及图标/声音/形状数据的独立声明均保留；科研汇报适配和保留策略的边界见 [演示资源说明](skills/rsk-research-workflow/references/ppt-master-notices.md)。这不改变本仓库其他部分的许可。


## v2.2.0 版本与改动

保留以上版本沿革。当前进阶研究资源固定于 [Cheng-I Wu / Academic Research Skills 3.24.5](https://github.com/Imbad0202/academic-research-skills/tree/945ab12a08a106dfe58a4233620371295ca59627)，继续适用 CC BY-NC 4.0，含非商业限制。演示制作固定于 [Hugo He / PPT Master 6.11.0](https://github.com/hugohe3/ppt-master/tree/f266a32917550b9adbeff692883c3068f8732c4a)，保留代码许可与素材单项声明。自然润色更新对照 [Siqi Chen / Humanizer 4.0.0](https://github.com/blader/humanizer/tree/a32f24407364c74c812b43c15926d638bee1e072)，相关许可见原有第三方说明。

本轮借鉴 [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills/tree/16c929d45e0f173009e6dc56c79e15058ce98060) 的按任务组织和验收思路，不打包其代码或文档。新指南、跨阶段映射与本地检查由本项目适配或编写；DOI 批查调用已注明来源的研究引擎规范化和状态判断逻辑。可选第三方 Python 包由使用者按需安装，许可各自适用。具体采用范围和专业资料见 [设计与方法来源](docs/METHODS.md)。

新增示例使用合成数据，文献库例外使用公开的文章与更正题录，不包含论文全文。原产品图与原生演示图保留，新配对图来自仓库内的合成 CSV 和分析脚本。新一轮实际模型输出与练习示意分开，参见 [任务记录](evals/integration-v22/REPORT.md)。没有新增仓库整体许可。
