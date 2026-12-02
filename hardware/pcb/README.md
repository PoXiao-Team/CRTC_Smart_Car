# CRTC2026 载板与接线资料

按电路版本选用原理图、接线表和打板文件。供电分配、舵机类型及驱动端子逐版变化，接线时以对应版本为准。

| 版本 | 工程文件 | 留档状态 |
| --- | --- | --- |
| V1 载板 | [立创 EDA 工程](CRTC2026_SmartCar_BaseBoard_V1/) · [BOM、网表与施工单](design/out/) | 保留 2026-10-15 的原理图与早期设计资料。 |
| V2 载板 | [立创 EDA 工程](CRTC2026_SmartCar_BaseBoard_V2/) · [Gerber](CRTC2026_SmartCar_BaseBoard_V2/gerber/Gerber_PCB1_2026-10-17.zip) · [实物对照图册](V2设计方案-实物对照版.html) | 100 × 70 mm 板框，双面 GND 铺铜。工程日志记录了 10 月 17 日的检查和下单，后续装车待核实。 |
| V3 载板 | [立创 EDA 原理图与 PCB](CRTC_PCB_V3/) | 留存工程文件。最终 ERC、DRC、Gerber 和制板情况待核实。 |
| 单 MG995 | [布局和接线表](Single_MG995_Car_20261027/) · [离线图册](Single_MG995_Car_20261027/design.html) | 80 × 80 mm 布局方案，99 个终端已做逻辑检查。 |
| 两 MG995 加两 SG90 | [R6 网表、端子和线束表](CustomArm_Car_EDA_R6_MiniPinNames_20261028/) · [离线图册](CustomArm_Car_EDA_R6_MiniPinNames_20261028/review.html) | 108 个终端已做逻辑检查。实际封装映射和带载待验证。 |

[电控与 PCB 收尾记录](../../docs/电控与PCB收尾记录.md) · [接线规范](../../docs/接线规范篇.md) · [打板记录](../../docs/PCB打板篇.md) · [自建元件库](CRTC.elib)

单 MG995 载板独立供电与布线布局预览

![单 MG995 载板的功能布局与端子位置](Single_MG995_Car_20261027/01_pcb_layout.png)
