# 吴鸿威 · Hongwei Wu

**深圳大学 · 工程力学**

我做机器人视觉控制、示范学习与人形运动训练，也把建筑材料的碳数据检索到原始声明的具体页和表格。这里收录了我的研究、实体机器人、机械设计和开源软件。

**[打开图文作品集 ↗](https://wuhongwei-szu.github.io/wuhongwei-szu/)**　·　[一页简历 PDF](resume.pdf)　·　[项目与结果出处](evidence/README.md)

## 代表项目

| [**OpenArm 三相机自主插管**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/) | [**T800 行走与转向**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/t800/) | [**建筑材料碳数据原文检索**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/) |
| --- | --- | --- |
| [![机身相机记录右腕将管插入 R0C1 方孔](assets/placetube-base.png)](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/) | [![EngineAI T800 在仿真棋盘地面行走和转向](assets/t800-steering.png)](https://wuhongwei-szu.github.io/wuhongwei-szu/p/t800/) | [![1,528 份环境产品声明和 28,615 页原文，材料规格、结果格与引文的关联示意](assets/lca-corpus.png)](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/) |
| 同组摆位闭爪首入 9/50 → 33/50。原版 C 在新摆位完整放管 38/50。 | 目标 0.75 m/s，500 步直行实测均速 0.738 m/s。 | 检索覆盖 1,528 份声明、28,615 页原文。 |
| 接入 PICO 示范和机身、双腕相机，训练抓取与搬运策略。机器人根据当前画面校正夹口，把管送入指定方孔后松手。 | 以 12 段行走基线为起点，完成 25 个关节、足踝、指令方向与运动先验的适配，在 512 个并行环境中调步态、验转向。 | 把材料规格、声明单位和生命周期阶段接到原始 PDF 的页码与表格单元。查询支持追问与规格更新，返回适用的 A1–A3 全球变暖潜势。 |

## 机器人装配

| 项目 | 我的工作与成果 |
| --- | --- |
| [**OpenArm 视觉与触觉插销**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/blindpeg/)<br>[本人 VR 控制与持久采集提交](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/4eeb205e369ea8c9fb63c829233709eb488d0d16) | 接通左右臂的遥操作、录制和 Mimic，结合三路 RGB、四路模拟光学触觉及关节状态，训练右臂把销插到底并稳定落座。 右臂两批各 50 个布局，分别完成 47 次、48 次。 |
| [**双臂示范重定向与叠方块**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/stackcube/) | 把 16 维关节目标转成 14 维双臂末端位姿和夹爪动作，用同一套示范贯通叠放、松手撤离、标注、扩增与策略训练。 420 步示范重定时为 840 步，末端跟踪误差 P95 从 7.7 降至 4.4 mm。 |
| [**自由孔座上的动态插销**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/piper/)<br>[官方 PiPER 模型](https://github.com/google-deepmind/mujoco_menagerie/tree/main/agilex_piper) | 搭建碰沿后会自然滚摆的孔座，用俯视 RGB 定位孔口，接入逆运动学下插、腕部六维力与整销几何距离测量。 15 mm 销、16.9 mm 孔，21 个轻摆布局通过插深和横偏验收。 |

## 人形运动

| 项目 | 我的工作与成果 |
| --- | --- |
| [**从单目视频到 G1 全身跟踪**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/g1/)<br>[完整动作视频](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/media/badminton.mp4) | 串起视频动作恢复、人体到机器人的关节重定向与跟踪策略训练，校正坐标系、关节对应和参考动作落地高度。 完整跟踪羽毛球风格参考动作 236 帧，持续 4.72 秒。 |
| [**T800 庆祝动作训练**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/celebration/)<br>[完整视频](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/media/celebration.mp4) | 将官方舞蹈参考接入训练，修复复位后的身体状态缓存与回放时序，从固定起点核对整段动作。 1,024 个并行环境、20,000 次更新，完整回放 21.08 秒。 |
| [**G1 到 T800 的快速出拳重定向**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/punch/)<br>[23.8 秒实录](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/media/taunt.mp4) | 将 Rapid Punch 参考动作从 G1 映射到 T800，校正肘部旋向与中立姿态，调整跟踪和动作变化率奖励。 1,024 个并行环境完成 8,000 次更新，回放全部 1,190 帧。 |

## 实体机器人与嵌入式

| 项目 | 我的工作与成果 |
| --- | --- |
| [**智能救援机器人**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/rescue/) | 我负责机械设计、视觉与整车控制联调。搭建差速底盘、分层结构和舵机取物机构，把识球、对准、抓取与投放接成整车流程。 完成救援车实物、机构 CAD 和上下位机控制联调。 |
| [**视觉循迹与智能运载小车**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/winter/) | 设计双层底板和槽口滑杆夹爪，用颜色、二值化和形态学处理提取行驶线与物块，连接视觉、循迹和停车取放。 交付整车装配、夹爪设计与循迹控制。 |
| [**Arduino 红外循迹搬运车**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/arduino/) | 两人共同把红外循迹、双电机驱动和舵机夹爪集成到原型，完成底盘、线路与搬运程序联调。 原型、装配图和控制程序形成配套交付。 |
| [**菜问 · 端侧食材解析与烹饪决策**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/caiwen/) | 参与基于 Hi3516CV610 的端侧食材解析与量化烹饪决策装置，团队参加第九届全国大学生嵌入式芯片与系统设计竞赛。 2026 芯片应用赛道 · 南部赛区三等奖。 |

## 机械设计与制造

| 项目 | 我的工作与成果 |
| --- | --- |
| [**工程制图与增材制造**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/additive/) | 参加第十九届“高教杯”全国大学生先进成图技术与产品信息建模创新大赛，以两人团队取得机械类增材制造赛道二等奖。 机械类 · 增材制造赛道二等奖。 |
| [**Gyroid 晶格轻量护颈枕**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/gyroid/) | 我与队友完成第十九届先进成图大赛决赛的产品设计说明书，把 Gyroid 隐式晶格与通风组件结合，并制作装配样件。 从晶格结构设计到装配样件。 |
| [**精擎智造 · 光学玻璃精密模压**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/optics/) | 负责整理团队的设备、样机、实验与仿真成果，逐项对应论文、专利材料和来源，形成技术成果册。 成果册收录 21 项专利材料、20 篇论文及 1 项省赛成果。 |

## 开源软件

| 项目 | 我的工作与成果 |
| --- | --- |
| [**Orby · 微信 AI 陪伴机器人**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/orby/)<br>[查看代码](https://github.com/wuhongwei-szu/orby) | 实现双账号会话路由、持久记忆、语音理解、多气泡回复和事件提醒，并为消息重试与收件游标恢复提供工具。 双通道共用上下文系统，开源发布 v0.3.1。 |
| [**Big Fish Terminal**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/big-fish/)<br>[代码与主题预览](https://github.com/wuhongwei-szu/big-fish-terminal) | 设计蓝灰雨夜主题、鲸鱼提示符和可换背景。实现 JSONC 配置备份与幂等安装，保留用户原有终端配置和快捷键。 一套可复用的主题、安装器和背景合成工具。 |
| [**DeepSeek Balance Widget**](https://wuhongwei-szu.github.io/wuhongwei-szu/p/balance/)<br>[代码与界面截图](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget) | 把 API 余额、当日与累计用量放进可拖动的桌面浮窗，支持托盘、缓存与 Windows DPAPI 加密。 轻量桌面监视器，支持本机编译和开机启动。 |
