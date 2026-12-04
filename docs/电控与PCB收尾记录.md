<p>
  <a href="../README.md">← 返回仓库首页</a>
  &nbsp;·&nbsp;
  <a href="https://poxiao-team.github.io/CRTC_Smart_Car/">在线 3D 展示 ↗</a>
  &nbsp;·&nbsp;
  <a href="../hardware/pcb/README.md">PCB 载板目录</a>
</p>

# CRTC2026 电控与 PCB 收尾记录

<p>
  <img src="https://img.shields.io/badge/Car02_Sim-67%2C807_Passing-0055a4?style=flat-square&labelColor=e6f1fc" alt="Car02 67807 Passing">
  <img src="https://img.shields.io/badge/MeArm_Sim-19_Passing-2b7bc8?style=flat-square&labelColor=e6f1fc" alt="MeArm 19 Passing">
  <img src="https://img.shields.io/badge/PCB_Revisions-V1%E2%80%93V3_%2F_R6-4c97df?style=flat-square&labelColor=e6f1fc" alt="PCB Revisions">
</p>

> [!IMPORTANT]
> 引脚定义、手柄操作映射与供电分配随车辆和载板版本变化，上车调试前务必先核对手头的底盘、电机驱动模块与接收器版本。

## 📋 成果与验证总表

| 成果 | 仓库文件 | 验证状态 |
| --- | --- | --- |
| **1 号车翻铲版本** | [原翻铲固件](../firmware/CRTC2026_L1_Fast_Checked/) · [工程日志](工程日志.md) | 工程日志记录了 10 月 14 日底盘与 PS2 实车操作，以及 10 月 17 日的舵机示教与翻铲调试。 |
| **Car02 双舵机** | [控制模块与验证记录](../firmware/CRTC_Car02/) | Keil ARMCC 构建成功，重新运行 ARM 指令仿真，11 组共 **67,807 项通过**。待核对上车后的方向、机械行程、供电和失联行为。 |
| **MeArm 四 SG90** | [独立固件](../firmware/CRTC2026_MeArm_SG90/) | CubeCLT 构建成功，**19 项 ARM 指令仿真通过**。逐轴点动和示教回放待实车验证。 |
| **V2 底板** | [原打样项目与 Gerber](../hardware/pcb/CRTC2026_SmartCar_BaseBoard_V2/) | 工程日志记录了 10 月 17 日下单，当时的 Gerber 随原目录保存。 |
| **V3 底板** | [立创 EDA 工程](../hardware/pcb/CRTC_PCB_V3/) | 保存原理图和 PCB 源文件。最终版的 ERC、DRC、Gerber 和制板情况待确认。 |
| **单 MG995 载板** | [布局、接线与物料表](../hardware/pcb/Single_MG995_Car_20261027/) | 完成 80 × 80 mm 布局方案和逻辑连接检查（99 终端），实际封装、布线、载流和带载待验证。 |
| **两 MG995 + 两 SG90 载板** | [R6 图册和网表](../hardware/pcb/CustomArm_Car_EDA_R6_MiniPinNames_20261028/) | 完成 108 个终端的连接数据复核；封装脚号映射、EDA 检查和带载待验证。 |

## 🔧 前胶轮、后麦轮的最后一次修正

架空测试时，实车反馈其余轮子方向正常，左后轮反向。随后只反转了 `PB1 / PA11` 对应的左后轮软件极性，保留其余参数。软件和电机接线只改一处，避免两次反相抵消。历史交付记录报编译通过、64 项仿真覆盖 256 种控制组合。修正版工程及 HEX 当前未找回，改版后的实车结果也待确认。

## 📌 版本间的引脚区别

| 版本 | 舵机信号引脚 | 关键差异 |
| --- | --- | --- |
| **Car02 双舵机** | `PA1`（MG995）、`PA2`（SG90） | 原车尾改作新车头，八个平移方向转 180°，`L1 / R1` 旋转方向照旧 |
| **单 MG995 方案** | `PB7`（MG995） | 两块驱动分别负责同侧前后轮，按该方案自己的接线表核对 |
| **MeArm 四 SG90** | `PB7`、`PB8`、`PB9`、`PA0` | 独立四轴机械臂控制；R6 载板为另一套两 MG995 + 两 SG90 设计，供电和行程应分别核对 |
