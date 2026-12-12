# 研究工作流资源的来源与使用范围

`resources/research-engine/` 包含 Cheng-I Wu 编写的
[Academic Research Skills](https://github.com/Imbad0202/academic-research-skills)
的工作流、角色指导、契约、辅助脚本与相关测试资料，固定版本为
`945ab12a08a106dfe58a4233620371295ca59627`（上游标注 3.24.5）。
本次更新保留本地 Windows 句柄读取、事务恢复和历史文件留存策略，适配旧筛选人标识。
具体差异见 [适配清单](research-engine-patches.json)，原始第三方说明见
[THIRD_PARTY](../resources/research-engine/THIRD_PARTY.md)。

Copyright (c) 2026 Cheng-I Wu.

这些材料按 **Creative Commons Attribution-NonCommercial 4.0 International
(CC BY-NC 4.0)** 提供。分发时保留署名、来源链接、许可及改动说明；使用范围包含
非商业限制。完整许可见 [LICENSE](../resources/research-engine/LICENSE)，
原作者说明见 [NOTICE](../resources/research-engine/NOTICE.md)。
这不改变原 Research-Starter-Kit 教程、自行编写的其他内容或其他第三方素材的权利状态，
也不为整个仓库新增统一许可。

YCC-Lover 维护本项目的七入口整合与 Codex 适配。改动包括按任务路由、内部工作流
入口重命名、固定版本来源链接、平台执行映射和本地文件约束适配。文件级来源与
哈希见 [资源清单](../resources/research-engine/source-manifest.json)。
独立适配并不意味着原项目的运行机制在 Codex 自动生效；实际可用性与验证范围
以本项目的运行记录为准。

平台映射另参考了作者维护的
[Codex 版本](https://github.com/Imbad0202/academic-research-skills-codex)，
固定版本 `71528d9349bcdacfbe94111f06d9e2d82215a44d`；未将其模型默认值或旧版资源
覆盖到本项目。原源码中尚未实施的功能与外部依赖，不应表述为本项目已经实现。
