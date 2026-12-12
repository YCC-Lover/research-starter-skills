# 从研究记录到可复核的共享说明

用于实验日志、数据代码清点、项目交接、投稿声明或汇报证据核对。只准备说辞或演练时不要擅自写文件、生成演示稿、外发内容或代用户发布。

## 今天的记录，明天能接手

- 按工作单元而非聊天轮次记录：日期/时区、匿名样本或对象 ID、问题、原始来源与版本、计划、实际过程及偏离、产物位置与校验信息、异常/失败、当下解释、待决点和下一步。保留失败记录与旧版，补记时注明补记依据与日期。未运行、运行中、执行结束、读回成功和结论确认分开。
- 避免把关键数值仅留在截图里。原始材料只读，派生数据保留变换、单位、缺失处理、环境与版本、随机性、输入和输出位置。量化结果能追到图、表和分析；质性研究记录材料范围、匿名化、分析决策与反例，不能公开可能重新识别个人的摘要或引文。
- 交接优先给当前可重现步骤、未满足的前提和一个能检验交接的例子，例如从一份获准的合成输入重建一张图。实际复跑需授权与可信代码，在独立位置验证输出及合理容差，不把环境能安装写成结果已复现。方法参考：[研究笔记](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004385) 与 [可复现计算](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003285)。

## 可用性声明：谁能拿到哪个版本

逐项区分数据、代码和材料。先核实目标载体当前政策及权属，再判断实际可获取性。参考 [FAIR](https://www.go-fair.org/fair-principles/) 和 [DataCite 元数据 4.6](https://datacite-metadata-schema.readthedocs.io/en/4.6/properties/) 中可识别、可定位、访问条件及版本相关字段；没有要求时不要把整套元数据标准塞进一句声明。允许认证的访问不等于无条件公开。具体期刊示例见 [PLOS ONE](https://journals.plos.org/plosone/s/data-availability)，不外推为其他期刊政策。

| 情形 | 优先交付 | 不得声称 |
| --- | --- | --- |
| 仓储/补充文件 | 版本、持久落地页或确切附件名、覆盖范围、使用条件、核验日期 | 仅凭预留 DOI 就称已开放 |
| 受控或第三方 | 限制原因、管理方、资格、合规申请方式、可公开部分 | 未获权利就承诺转发全部原始材料 |
| 按申请提供 | 先核对是否符合目标政策、申请渠道、可提供内容与批准条件 | 作者一定会批准，或政策必然允许 |
| 尚未发布/不适用 | 明确当前状态、未完成项，或为什么没有相应产物 | 用“未产生新数据”掩盖分析代码与复用数据 |

[check_access.py](../scripts/check_access.py) 仅离线检查 UTF-8 TSV 的完整性。字段顺序：`id kind route status version location terms procedure verified_on`，制表符分隔。`kind` 为 `data/code/materials`；`route` 为 `repository/supplement/controlled/third_party/request/not_applicable`；`status` 为 `planned/reserved/available/restricted/not_applicable`。核验日期 `YYYY-MM-DD`，没有则留空或 `-`。不要写密码、密钥、临时签名链接或可识别个人的信息。公开落地页尽量用稳定无参数的 HTTPS 地址。

```text
python <本技能>/scripts/check_access.py access.tsv
```

`0` 表中没发现所列缺项；`1` 有待核项；`2` 输入或状态不合法。工具不访问网络，不核查内容和权利。获准后对公开链接再用不依赖本人账号的方式核对可见版本和实际可下载范围；受控材料仅核对批准的流程，不绕过权限。未实查只称“作者提供/声明”，不能改成“已验证可下载”。

## 同一份材料如何转成汇报

1. 先定听众来做什么决定。组会关心下一步取舍，答辩关心贡献和限制，学术会议要给跨领域听众足够的背景。准备每页一句判断、一处对应依据、一个转场；按时长分配重点，给提问或切页留余量，不能把预算当实测时间。
2. 重要数字复核来源、口径、图例和版本。准备一页备用材料解释影响结论的最强质疑。稿件更新时沿 [追踪表](../../research-starter-paper/references/delivery-map.md) 检查旧图、讲稿和备注，不把不同版本拼成新发现。
3. 只有请求文件才进入 [演示制作](presentations.md)，保护模板母版与原生对象，检查最终显示和可编辑性。只练习走 [演练](rehearsal.md)，每轮一问，依据回答继续；不用事先泄露标准答案。参考 [口头报告实践](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.0030077)。
