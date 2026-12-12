# 吴鸿威 · Hongwei Wu

**深圳大学 · 工程力学**　/　Robot Learning · Humanoid Control · AI Agents

我用视觉和触觉做机器人精密装配，也训练人形机器人行走。在建筑碳数据研究中，我让 AI 智能体把每个答案追溯到原始表格。

**[交互作品集](https://wuhongwei-szu.github.io/wuhongwei-szu/)**　·　[中文简历](https://wuhongwei-szu.github.io/wuhongwei-szu/resume.pdf)　·　[English CV](https://wuhongwei-szu.github.io/wuhongwei-szu/resume-en.pdf)　·　[公开数据与复算方法](evidence/README.md)

## PlaceTube　让双臂机器人把管放稳

[![PlaceTube 仿真第 071 回合，机身和双腕三路画面同步，点击查看各阶段](assets/placetube-071.gif)](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/#replay)

直径 28 mm 的管要放进 30 mm 宽的方孔，居中时每侧只有 **1 mm** 间隙。我在 OpenArm 仿真中接入三路相机和 PICO 示范，适配抓取扩散策略的视觉编码器，再用纠正示范微调另一套搬运策略。抓取时沿参考动作实时纠偏，靠近孔口后由左腕主动取景，右手对孔下插。

**38/50 个新摆位完成放管**。从离桌到插深超过 25 mm 必须保持同一次夹持，松手后还要留在孔内。同一组试验里，有 **16/50** 在最后一帧也达到了更严的深度、姿态和孔壁净空要求。另用 4 条录制轨迹核对重构前后的控制输出，4,702 条动作一致。

[三机位分段回放](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/#replay) · [逐例切换判据](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/#trials) · [150 条评测记录](evidence/placetube.csv) · [用 Python 复算](evidence/placetube.py)

## 论文与 AI 智能体

**AAAI 2027 · [AI for Social Impact](https://aaai.org/conference/aaai/aaai-27/aisi-call/) · 已录用 · 第三作者**

*Auditable BOM-to-LCA Matching: Separating Retrieval, Policy, and Feedback in Carbon-Disclosure Pipelines*<br>
Kaiqi Huang, Yizhang Zhou, **Hongwei Wu**, Bin Chen, Wei W. Xing

我复现了四种物料匹配基线，在 ecoinvent 和环境产品声明目录上比较检索结果，定位缩写、专业代号和描述粒度造成的误配。

后续在 [LCA Agent](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/) 中，我把检索延伸到 1,528 份环境产品声明的 28,615 页原文。保持 161 个答案不变，只换错引用单元格，单看数字仍有 161/161 通过，加入证据核验后为 0/161。

[切换石膏板厚度，核对原文页码](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/#example) · [评分器对照与模型实测](evidence/lca.md) · [表格定位提速至 2.10 倍的六轮计时](evidence/lca.md#表格定位的速度与一致性)

## 机器人实验

| 项目 | 我的工作与测量结果 |
| --- | --- |
| [真机点云](https://wuhongwei-szu.github.io/wuhongwei-szu/p/pointcloud/#cloud) | 接入侧面深度相机，完成四机位静止联采。回放另两条基座序列共 809 帧，逐帧核对新侧机位的[棋盘格检测](evidence/pointcloud.md)。 |
| [PiPER 动态插销](https://wuhongwei-szu.github.io/wuhongwei-szu/p/piper/) | 用双指受力修正倾转孔座上的下插，仿真触底从 27/48 提至 36/48。再加入边缘停压，保持 36/48，实际下插的 46 次全程腕力峰值中位数从 32.02 N 降至 9.66 N。 |
| [BlindPeg](https://wuhongwei-szu.github.io/wuhongwei-szu/p/blindpeg/) | 训练融合三路视觉和四路模拟触觉的右臂 ACT 策略，两批仿真连续落座 3 秒分别为 47/50 和 48/50。[遥操作与采集实现](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/4eeb205e369ea8c9fb63c829233709eb488d0d16) |
| [StackCube](https://wuhongwei-szu.github.io/wuhongwei-szu/p/stackcube/) | 把双臂关节示范重定向到末端控制，调整时序后跟踪误差的 95 分位从 7.7 mm 降到 4.4 mm。 |
| [T800 行走与转向](https://wuhongwei-szu.github.io/wuhongwei-szu/p/t800/#replay) | 适配 25 关节运动先验，0.75 m/s 指令下仿真直行均速 0.738 m/s，448/500 步单脚支撑。顺、逆时针转向各 1,000 步。[代码与训练曲线](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio) |
| [G1 全身跟踪](https://wuhongwei-szu.github.io/wuhongwei-szu/p/g1/#replay) | 从单目视频恢复动作，完成 [236 帧羽毛球动作跟踪](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/evidence/badminton_acceptance.json)。另在 T800 上复现[庆祝动作](https://wuhongwei-szu.github.io/wuhongwei-szu/p/celebration/)和[快速出拳](https://wuhongwei-szu.github.io/wuhongwei-szu/p/punch/)。 |

## 设计、制造与开源工具

- **实物与竞赛**　[救援机器人](https://wuhongwei-szu.github.io/wuhongwei-szu/p/rescue/) · [视觉运载车](https://wuhongwei-szu.github.io/wuhongwei-szu/p/winter/) · [循迹搬运车](https://wuhongwei-szu.github.io/wuhongwei-szu/p/arduino/) · [菜问 · 嵌入式芯片与系统设计竞赛南部赛区三等奖](https://wuhongwei-szu.github.io/wuhongwei-szu/p/caiwen/)
- **机械设计**　[高教杯增材制造二等奖](https://wuhongwei-szu.github.io/wuhongwei-szu/p/additive/) · [Gyroid 晶格样件](https://wuhongwei-szu.github.io/wuhongwei-szu/p/gyroid/) · [光学玻璃精密模压成果整理](https://wuhongwei-szu.github.io/wuhongwei-szu/p/optics/)
- **开源软件**　[Orby · 微信 AI 助手](https://github.com/wuhongwei-szu/orby) · [Big Fish Terminal](https://github.com/wuhongwei-szu/big-fish-terminal) · [DeepSeek Balance Widget](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget) · [并发写入、失败回滚与缓存恢复测试](evidence/README.md#查看开源工具的失败恢复测试)
