# 破晓战队 CRTC2026 · 四麦轮翻铲小车

重庆大学机器人训练大赛项目归档。1 号车用 STM32 和 PS2 手柄控制四个麦克纳姆轮，以舵机带动前端翻铲收集地面方块。已记录的实车装配使用红色 V1 铲、蓝色舵机支架和透明收纳盒。

[![破晓战队 1 号车结构模型，红色翻铲、蓝色底盘、四枚黄黑麦克纳姆轮和透明收纳盒](docs/showcase/rover-preview.jpg)](https://poxiao-team.github.io/CRTC_Smart_Car/)

**[打开交互展示](https://poxiao-team.github.io/CRTC_Smart_Car/)** · [离线 HTML](docs/index.html) · [电控与 PCB 收尾记录](docs/电控与PCB收尾记录.md)

可拖动旋转、缩放、展开装配，并切换翻铲姿态。模型根据队内实拍重建，局部尺寸为近似值。离线查看时下载或克隆仓库，直接用浏览器打开 `docs/index.html`。

## 实车照片

| 侧视 · 翻铲、麦轮和收纳盒 | 车头 · 舵机与翻铲支架 |
| --- | --- |
| ![铲车侧面，红色翻铲立在透明收纳盒前](docs/showcase/rover-side.jpg) | ![铲车车头，蓝色支架托住舵机，红色铲板位于上方](docs/showcase/rover-front.jpg) |

## 成果与验证

| 模块 | 项目结果 | 工程资料 |
| --- | --- | --- |
| 1 号铲车 | 留有麦轮底盘、PS2 遥控及平地方块收集的实车记录。V2 弧面铲与阶梯收纳舱是后续设计。 | [机械结构](docs/机械篇.md) · [遥控与指令](docs/遥控与指令篇.md) · [工程日志](docs/工程日志.md) |
| 电控变体 | Car02 双舵机控制模块复验通过 67,807 项仿真，MeArm 四 SG90 独立固件复验通过 19 项。两套更新均待实车确认。 | [原翻铲固件](firmware/CRTC2026_L1_Fast_Checked/) · [Car02](firmware/CRTC_Car02/) · [MeArm](firmware/CRTC2026_MeArm_SG90/) |
| 载板与供电 | V2 留存下单时的 Gerber，V3 留存立创 EDA 工程。单 MG995 与多舵机 R6 各有布局、接线和网表。 | [硬件](docs/硬件篇.md) · [接线](docs/接线规范篇.md) · [PCB 目录](hardware/pcb/README.md) · [打板记录](docs/PCB打板篇.md) |
| 视觉与无线 | 留存 ROS 2、OpenCV 和 YOLOv8 的视觉代码与实验记录，整车部署和联调状态见分册。 | [视觉篇](docs/视觉篇.md) · [视觉与通信代码](firmware/For_the_break_of_down/) |

前胶后麦版本留有最后一次左后轮极性修正记录，修正版源码和 HEX 暂未找回。[版本与验证边界](docs/电控与PCB收尾记录.md)

## 团队与来源

王紫依（队长、机械）、湛俊锋（电控）、谭翔珂（电控、硬件）、刘金昊（视觉）、蓝朝棣（机动协作）。

[赛场与整车约束](docs/赛事规则解析.md) · [第三方项目与许可](docs/开源项目说明.md)
