<p>
  <a href="../../README.md">← 返回仓库首页</a>
  &nbsp;·&nbsp;
  <a href="../../docs/电控与PCB收尾记录.md">电控与 PCB 收尾记录</a>
  &nbsp;·&nbsp;
  <a href="https://poxiao-team.github.io/CRTC_Smart_Car/#pcb">在线蓝图画廊 ↗</a>
</p>

# CRTC2026 载板与接线资料

<p>
  <img src="https://img.shields.io/badge/EasyEDA-e6f1fc?style=flat-square&logo=kicad&logoColor=0055a4" alt="EasyEDA">
  <img src="https://img.shields.io/badge/Single_MG995-80%C3%9780mm_%C2%B7_99_Nets-0055a4?style=flat-square&labelColor=e6f1fc" alt="Single MG995">
  <img src="https://img.shields.io/badge/Multi_Servo_R6-108_Terminals_Checked-2b7bc8?style=flat-square&labelColor=e6f1fc" alt="R6 Checked">
</p>

按电路版本选用原理图、接线表和打板文件。供电分配、舵机类型及驱动端子逐版变化，接线与制板时以对应版本目录为准。

## 📋 载板版本索引

| 版本 | 工程文件 | 留档状态 |
| --- | --- | --- |
| **V1 载板** | [立创 EDA 工程](CRTC2026_SmartCar_BaseBoard_V1/) · [BOM、网表与施工单](design/out/) | 保留 2026-10-15 的原理图与早期设计资料。 |
| **V2 载板** | [立创 EDA 工程](CRTC2026_SmartCar_BaseBoard_V2/) · [Gerber](CRTC2026_SmartCar_BaseBoard_V2/gerber/Gerber_PCB1_2026-10-17.zip) · [实物对照图册](V2设计方案-实物对照版.html) | 100 × 70 mm 板框，双面 GND 铺铜。工程日志记录了 10 月 17 日的检查和下单，后续装车待核实。 |
| **V3 载板** | [立创 EDA 原理图与 PCB](CRTC_PCB_V3/) | 留存工程文件。最终 ERC、DRC、Gerber 和制板情况待核实。 |
| **单 MG995** | [布局和接线表](Single_MG995_Car_20261027/) · [离线图册](Single_MG995_Car_20261027/design.html) | 80 × 80 mm 布局方案，99 个终端已完成逻辑检查。 |
| **两 MG995 + 两 SG90** | [R6 网表、端子和线束表](CustomArm_Car_EDA_R6_MiniPinNames_20261028/) · [离线图册](CustomArm_Car_EDA_R6_MiniPinNames_20261028/review.html) | 108 个终端已完成逻辑检查。实际封装映射和带载待验证。 |

相关文档：[接线规范](../../docs/接线规范篇.md) · [打板记录](../../docs/PCB打板篇.md) · [自建元件库](CRTC.elib)

## 🖼️ 核心布局与供电蓝图

<table>
  <tr>
    <td width="50%" align="center">
      <a href="Single_MG995_Car_20261027/01_pcb_layout.png">
        <img src="Single_MG995_Car_20261027/01_pcb_layout.png" alt="单 MG995 载板功能布局与端子位置" width="100%">
      </a>
      <sub><strong>单 MG995 ·</strong> 80 × 80 mm 功能布局与四轮就近出线</sub>
    </td>
    <td width="50%" align="center">
      <a href="Single_MG995_Car_20261027/02_power_tree.png">
        <img src="Single_MG995_Car_20261027/02_power_tree.png" alt="单 MG995 载板供电树" width="100%">
      </a>
      <sub><strong>单 MG995 ·</strong> 逻辑 / 舵机双路独立稳压供电树</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="CustomArm_Car_EDA_R6_MiniPinNames_20261028/01_power_existing_parts.png">
        <img src="CustomArm_Car_EDA_R6_MiniPinNames_20261028/01_power_existing_parts.png" alt="多舵机 R6 载板供电方案" width="100%">
      </a>
      <sub><strong>多舵机 R6 ·</strong> 既有器件供电分配</sub>
    </td>
    <td width="50%" align="center">
      <a href="CustomArm_Car_EDA_R6_MiniPinNames_20261028/02_stm32_servo_ps2_pins.png">
        <img src="CustomArm_Car_EDA_R6_MiniPinNames_20261028/02_stm32_servo_ps2_pins.png" alt="多舵机 R6 STM32 引脚映射" width="100%">
      </a>
      <sub><strong>多舵机 R6 ·</strong> STM32 舵机与 PS2 引脚映射</sub>
    </td>
  </tr>
</table>
