<div align="center">

<a href="https://poxiao-team.github.io/CRTC_Smart_Car/">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/showcase/readme-hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/showcase/readme-hero-light.svg">
    <img alt="破晓战队 CRTC2026 · 四麦轮翻铲小车" src="docs/showcase/readme-hero-light.svg" width="100%">
  </picture>
</a>

<br>

<a href="https://poxiao-team.github.io/CRTC_Smart_Car/">
  <img src="https://readme-typing-svg.demolab.com/?font=JetBrains+Mono&weight=600&size=15&duration=3200&pause=1400&color=B58600&center=true&vCenter=true&width=700&height=36&lines=STM32F103+%2B+PS2+Mecanum+Rover+%C2%B7+Interactive+3D+Assembly;Car02+Dual-Servo+Firmware+%C2%B7+67%2C807+ARM+Simulation+Checks;MeArm+4-SG90+%C2%B7+V1%E2%80%93V3+%2F+R6+PCBs+%C2%B7+YOLOv8+%26+ROS+2+Vision" alt="动态工程摘要" />
</a>

<p>
  <a href="https://github.com/PoXiao-Team/CRTC_Smart_Car/actions/workflows/verify.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/PoXiao-Team/CRTC_Smart_Car/verify.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=1a1714&label=CI%20Verify&labelColor=ffd300&color=1a1714" alt="CI Verify">
  </a>
  <a href="https://poxiao-team.github.io/CRTC_Smart_Car/">
    <img src="https://img.shields.io/website?url=https%3A%2F%2Fpoxiao-team.github.io%2FCRTC_Smart_Car%2F&up_message=LIVE&down_message=CHECK&style=for-the-badge&logo=githubpages&logoColor=ffd300&label=3D%20Showcase&labelColor=1a1714&color=ffd300" alt="3D Showcase">
  </a>
  <a href="https://github.com/PoXiao-Team/CRTC_Smart_Car/commits/main">
    <img src="https://img.shields.io/github/last-commit/PoXiao-Team/CRTC_Smart_Car?style=for-the-badge&logo=git&logoColor=1a1714&label=Updated&labelColor=fcf4df&color=1a1714" alt="Last Commit">
  </a>
  <img src="https://img.shields.io/github/repo-size/PoXiao-Team/CRTC_Smart_Car?style=for-the-badge&label=Repo%20Size&labelColor=fcf4df&color=5c5548" alt="Repo Size">
</p>

<p>
  <img src="https://img.shields.io/badge/STM32F103-fcf4df?style=flat-square&logo=stmicroelectronics&logoColor=1a1714" alt="STM32F103">
  <img src="https://img.shields.io/badge/C_Firmware-fcf4df?style=flat-square&logo=c&logoColor=1a1714" alt="C Firmware">
  <img src="https://img.shields.io/badge/EasyEDA_PCB-fcf4df?style=flat-square&logo=kicad&logoColor=1a1714" alt="EasyEDA PCB">
  <img src="https://img.shields.io/badge/ROS_2_%26_YOLOv8-fcf4df?style=flat-square&logo=ros&logoColor=1a1714" alt="ROS 2 and YOLOv8">
  <img src="https://img.shields.io/badge/Canvas_3D-fcf4df?style=flat-square&logo=html5&logoColor=1a1714" alt="Canvas 3D">
</p>

<p>
  <a href="https://poxiao-team.github.io/CRTC_Smart_Car/"><strong>在线 3D 交互展示 ↗</strong></a>
  &nbsp;·&nbsp;
  <a href="#-整车模型与实拍">模型与实拍</a>
  &nbsp;·&nbsp;
  <a href="#-系统架构与变体演进">系统架构</a>
  &nbsp;·&nbsp;
  <a href="#-成果与验证矩阵">成果与验证</a>
  &nbsp;·&nbsp;
  <a href="#-载板蓝图与引脚速查">载板与引脚</a>
  &nbsp;·&nbsp;
  <a href="docs/电控与PCB收尾记录.md">收尾交接记录</a>
</p>

</div>

<p align="center">
  <img src="docs/showcase/section-divider.svg" alt="" width="100%">
</p>

重庆大学机器人训练大赛（CRTC2026）**破晓战队**结赛工程归档。1 号车采用 STM32 与 PS2 手柄控制四个麦克纳姆轮，以舵机驱动前端红色 V1 翻铲，将平地上的方块抬入透明收纳盒。本仓库完整收录整车 3D 交互展示、三套电控固件变体、V1–V3 及 R6 载板资料、视觉实验代码与工程日志。

> [!TIP]
> **直接体验交互 3D 整车**：打开 [在线交互展示](https://poxiao-team.github.io/CRTC_Smart_Car/)（或克隆后直接用浏览器离线打开 [`docs/index.html`](docs/index.html)），可自由拖动旋转、缩放、**一键展开装配**、**切换翻铲姿态**，并体验 PS2 麦轮全向映射示意与 PCB 蓝图画廊。

---

## 🚗 整车模型与实拍

<table>
  <tr>
    <td width="34%" align="center" valign="top">
      <a href="https://poxiao-team.github.io/CRTC_Smart_Car/">
        <img src="docs/showcase/rover-preview.jpg" alt="破晓战队 1 号车交互 3D 结构模型" width="100%">
      </a>
      <p><strong>交互 3D 结构模型</strong><br><sub>按实拍重建，支持旋转、展开装配与翻铲动作演示（<a href="https://poxiao-team.github.io/CRTC_Smart_Car/">点击体验 ↗</a>）</sub></p>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="docs/showcase/rover-side.jpg">
        <img src="docs/showcase/rover-side.jpg" alt="铲车侧面，红色翻铲立在透明收纳盒前" width="100%">
      </a>
      <p><strong>实车侧视</strong><br><sub>红色 V1 翻铲、黄黑麦克纳姆轮与上层透明收纳盒</sub></p>
    </td>
    <td width="33%" align="center" valign="top">
      <a href="docs/showcase/rover-front.jpg">
        <img src="docs/showcase/rover-front.jpg" alt="铲车车头，蓝色支架托住舵机，红色铲板位于上方" width="100%">
      </a>
      <p><strong>实车车头特写</strong><br><sub>蓝色 3D 打印舵机支架与前端翻铲直连结构</sub></p>
    </td>
  </tr>
</table>

<p align="center">
  <img src="docs/showcase/section-divider.svg" alt="" width="100%">
</p>

## 🏗️ 系统架构与变体演进

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  subgraph CTRL["操控与感知输入"]
    direction TB
    PS2["PS2 2.4G 手柄<br/>八向平移 · L1/R1 旋转 · 舵机点动"]
    VIS["视觉与无线实验<br/>ROS 2 · OpenCV · YOLOv8 · ESP32"]
  end

  subgraph FW["STM32F103 固件矩阵"]
    direction TB
    F1["1号车原翻铲固件<br/>CRTC2026_L1_Fast_Checked"]
    F2["Car02 双舵机变体<br/>Keil 重建 · 67,807 项 ARM 仿真"]
    F3["MeArm 四 SG90 变体<br/>CubeCLT 重建 · 19 项 ARM 仿真"]
  end

  subgraph HW["自研载板与机械执行"]
    direction TB
    PCB["载板演进<br/>V1 → V2 (已打样) → V3 / 单 MG995 / R6"]
    ACT["执行机构<br/>四麦轮底盘 · V1 红色翻铲 · 透明收纳舱"]
  end

  PS2 --> F1
  PS2 --> F2
  PS2 --> F3
  VIS -.-> F1
  F1 --> PCB
  F2 --> PCB
  F3 --> PCB
  PCB --> ACT
```

---

## 📊 成果与验证矩阵

| 模块 | 核心成果与复验状态 | 工程资料与源码入口 |
| --- | --- | --- |
| **1 号翻铲车** | 保留四麦轮底盘、PS2 遥控与平地方块收集的实车调试记录；V2 弧面铲与阶梯收纳舱作为后续演进设计留档。 | [机械篇](docs/机械篇.md) · [遥控与指令](docs/遥控与指令篇.md) · [工程日志](docs/工程日志.md) |
| **电控固件变体** | **Car02** 双舵机控制模块 ARMCC 重建并通过 **67,807 项** ARM 仿真；**MeArm** 四 SG90 独立固件 CubeCLT 重建并通过 **19 项**仿真（更新版实车与无线失联待实测）。 | [原翻铲固件](firmware/CRTC2026_L1_Fast_Checked/) · [Car02](firmware/CRTC_Car02/) · [MeArm](firmware/CRTC2026_MeArm_SG90/) · [收尾记录](docs/电控与PCB收尾记录.md) |
| **载板与供电** | **V2** 留存下单 Gerber 与实物对照图册；**V3** 留存立创 EDA 工程；**单 MG995**（80×80 mm / 99 终端）与 **多舵机 R6**（108 终端）均完成逻辑网表核对。 | [硬件篇](docs/硬件篇.md) · [接线规范](docs/接线规范篇.md) · [PCB 目录](hardware/pcb/README.md) · [打板记录](docs/PCB打板篇.md) |
| **视觉与无线** | 留存 ROS 2、OpenCV、YOLOv8（含 `best.pt` 权重与 `host_infer.py`）及 ESP32 通信实验代码。 | [视觉篇](docs/视觉篇.md) · [视觉与通信源码](firmware/For_the_break_of_down/) |

---

## 🔌 载板蓝图与引脚速查

<details open>
<summary><strong>📐 展开查看：单 MG995 与多舵机 R6 载板布局 / 供电 / 引脚蓝图</strong></summary>
<br>
<table>
  <tr>
    <td width="50%" align="center">
      <a href="hardware/pcb/Single_MG995_Car_20261027/01_pcb_layout.png">
        <img src="docs/showcase/pcb/single_mg995_layout.png" alt="单 MG995 载板 80×80 mm 功能布局" width="100%">
      </a>
      <sub><strong>单 MG995 ·</strong> 80 × 80 mm 载板功能布局与左右双驱就近出线</sub>
    </td>
    <td width="50%" align="center">
      <a href="hardware/pcb/Single_MG995_Car_20261027/02_power_tree.png">
        <img src="docs/showcase/pcb/single_mg995_power.png" alt="单 MG995 独立供电树与共地结构" width="100%">
      </a>
      <sub><strong>单 MG995 ·</strong> 逻辑 5V 与舵机 5V 独立稳压供电树</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="hardware/pcb/CustomArm_Car_EDA_R6_MiniPinNames_20261028/01_power_existing_parts.png">
        <img src="docs/showcase/pcb/r6_power.png" alt="多舵机 R6 载板供电分配图" width="100%">
      </a>
      <sub><strong>多舵机 R6 ·</strong> 两 MG995 + 两 SG90 供电分配方案</sub>
    </td>
    <td width="50%" align="center">
      <a href="hardware/pcb/CustomArm_Car_EDA_R6_MiniPinNames_20261028/02_stm32_servo_ps2_pins.png">
        <img src="docs/showcase/pcb/r6_pins.png" alt="多舵机 R6 STM32 舵机与 PS2 引脚映射" width="100%">
      </a>
      <sub><strong>多舵机 R6 ·</strong> STM32 舵机通道与 PS2 接收器引脚映射（108 终端逻辑复核）</sub>
    </td>
  </tr>
</table>
</details>

<details>
<summary><strong>📌 展开查看：不同版本舵机与驱动引脚区别速查</strong></summary>
<br>

| 方案版本 | 舵机信号引脚 | 备注与注意事项 |
| --- | --- | --- |
| **Car02 双舵机** | `PA1`（MG995）、`PA2`（SG90） | 原车尾改作新车头，八向平移转 180°，`L1/R1` 旋转沿用；`PA0` 保留四档 PWM |
| **单 MG995 载板** | `PB7`（MG995） | 左右两块驱动分别控制同侧前后轮，接线以 [单 MG995 接线表](hardware/pcb/Single_MG995_Car_20261027/接线表.md) 为准 |
| **MeArm 四 SG90** | `PB7`、`PB8`、`PB9`、`PA0` | 独立四轴点动与示教回放固件；与 R6 载板供电/行程需分别核对 |
| **前胶后麦修正记录** | `PB1` / `PA11`（左后轮软件极性反转） | 仅反转软件极性保留硬件接线；修正版工程与 HEX 待找回，实车结果待确认 |

</details>

<details>
<summary><strong>🗂️ 展开查看：仓库目录结构与全部分册索引</strong></summary>

```text
CRTC_Smart_Car/
├── .github/workflows/verify.yml   # 自动化校验展示页资产、SVG 与仿真报告 JSON
├── docs/                          # GitHub Pages 在线 3D 展示页 + 10 份工程文档
│   ├── index.html                 # 1 号车交互 3D 模型、PS2 麦轮示意与 PCB 蓝图画廊
│   ├── showcase/                  # 3D 渲染脚本、实车照片、双主题蓝图与 PCB 预览图
│   ├── 电控与PCB收尾记录.md          # 正式交接总览（版本对照与验证状态）
│   ├── 机械篇.md / 硬件篇.md / 接线规范篇.md / PCB打板篇.md
│   └── 遥控与指令篇.md / 视觉篇.md / 工程日志.md / 赛事规则解析.md / 开源项目说明.md
├── firmware/
│   ├── CRTC2026_L1_Fast_Checked/  # 1 号车翻铲原固件与测试
│   ├── CRTC_Car02/                # Car02 双舵机控制模块与 67,807 项仿真报告
│   ├── CRTC2026_MeArm_SG90/       # MeArm 四 SG90 独立固件与 19 项仿真
│   └── For_the_break_of_down/     # YOLOv8 / ROS 2 视觉与 ESP32 通信实验代码
└── hardware/pcb/                  # V1–V3 立创 EDA 工程、V2 Gerber、单 MG995 与 R6 图册
```

</details>

> [!NOTE]
> **实车与仿真验证边界**
> - 网页 3D 模型按队内实拍重建，局部尺寸为近似值，翻铲与展开动画用于说明结构原理。
> - Car02（67,807 项）与 MeArm（19 项）复验均为 ARM Cortex-M3 指令级仿真结果，更新版上车后的实际方向、行程、供电带载与无线失联表现仍待实车核验。
> - V3、单 MG995 与 R6 载板的实际封装、物理布线、载流与带载能力待制板实测。

<p align="center">
  <img src="docs/showcase/section-divider.svg" alt="" width="100%">
</p>

## 👥 破晓战队成员

| 成员 | 分工 |
| --- | --- |
| **王紫依** | 队长 · 机械结构 |
| **湛俊锋** | 电控开发 |
| **谭翔珂** | 电控开发 · 硬件与 PCB |
| **刘金昊** | 视觉与算法 |
| **蓝朝棣** | 机动协作 |

相关参考：[赛场与整车约束](docs/赛事规则解析.md) · [第三方开源项目与许可](docs/开源项目说明.md)

<br>

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:fcf4df,55:ffe047,100:ffd300&height=110&section=footer&text=PoXiao%20Team%20%C2%B7%20Chongqing%20University%20%C2%B7%20CRTC2026&fontSize=17&fontColor=1a1714&fontAlignY=72" alt="Footer Wave" width="100%" />
</p>
