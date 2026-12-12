# 参与完善

欢迎贡献真实场景、清晰的任务提示词、维护脚本和有依据的纠错。不要求先参与整套科研流程。

## 提交方式

先运行 `python -B -S scripts/try_examples.py` 查看七项公开预设结果。新增方法时请附原始出处、适用条件、最小合成输入、正例和至少一个应拒绝或需复核的例子。文档改动保留中英首页两张原预览和公开练习；不可把失败轮次抹去或修改旧快照来通过验证。

1. Fork 或 clone 仓库，读取 [AGENTS.md](AGENTS.md) 及相关技能入口。
2. 将改动限定在对应场景、模块或工具；保留用户选择、证据边界与来源关系。
3. 执行下方校验，提交 Pull Request，说明输入、预期交付、实际变更及未验证部分。

~~~text
python -m pip install -r requirements-dev.txt
python scripts/validate_skills.py
python -O scripts/validate_skills.py
python scripts/validate_behavior_eval.py
python -m unittest discover -s tests -v
~~~

本维护者的 Windows 中间产物与缓存按 AGENTS.md 放在 D/E，不批量删除。其他环境遵循其用户指令和允许的工作目录。新增图像需更新 docs/images/manifest.json，使用原创或明确有权公开的素材；不要复制原教程图片。

修改技能或评测输入会影响已记录输出的适用性。按 [评测协议](evals/README.md) 确认需重测的任务，保存此前结果及新一轮，不仅更新哈希来伪装已验证。加载组的实际相关参考与输入保持可追溯；工程完整性检查不替代行为判断。真实模型运行需获得使用者允许，不在 PR 的 CI 中自动消耗模型服务。

使用 `python scripts/validate_behavior_eval.py --impact` 查看当前题目的受影响依赖。历史运行用自己的来源快照核对，不要求旧答复匹配新指令；当前入口或实际依赖变更仍需相应验证。新增 NumPy 仅供可选导数工具及开发测试，不能让基础安装依赖科学绘图环境。

## 一个好的示例包含什么

- 具体任务、可公开的输入材料与工具条件。
- 可改写提示词和交付目标，或明确标注的手工输出示意。
- 数值、引用、读取范围、修改状态与权限方面的检查点。
- 合成数据、虚构意见、真实匿名案例与实际模型运行记录的明确区分。

真实案例只提交有权公开且充分脱敏的材料。不要上传未发表稿件、实验原始数据、个人信息、凭证或聊天日志。不能证明已运行的案例，不标为实测效果。

## 修改来源

方法论来源为 [Research-Starter-Kit](https://github.com/LAMDA-NeSy/Research-Starter-Kit)。修改提炼时记录教程、实际阅读范围和定位；新增来源未读全文时不得更新为已读。不把原创补充归因于原作者。

本仓库尚未增加整体许可或原创素材许可；公开可读不等于已经授予任意再分发权限。贡献前确认自己有权提交材料，发布范围见 [NOTICE.md](NOTICE.md)。不为 Star 数要求夸大效果、刷量、伪造案例或进行骚扰式推广。
