# 项目与结果出处

[交互作品集](https://wuhongwei-szu.github.io/wuhongwei-szu/) · [中文简历](../resume.pdf) · [English CV](../resume-en.pdf) · [论文与个人贡献](lca.md)

## 可复算的实验

在本仓库根目录运行以下命令，只需 Python 3.10 或更高版本的标准库。

```bash
python evidence/placetube.py
python evidence/boards.py
```

- **双臂插管**　[150 条事件记录](placetube.csv)包含同一批摆位的 B/C 各 50 条以及独立 C 的 50 条。[脚本](placetube.py)按事件顺序复算完整放管，分别得到 37/50、45/50、38/50。
- **侧机检出**　[421 帧检测记录](boards.csv)按画面区域保留定位和角点状态。[脚本](boards.py)统计桌面、右侧和左侧完整检出，依次为 60/421、20/421、0/421。
- **人形步态**　[独立运动仓库](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio#从原始轨迹复算三个回放)保留了 2,500 个控制步的原始记录。在该仓库运行 `python scripts/check_replays.py`，可重算指令方向速度和足底接触指标。

## 项目资料

| 项目 | 可以直接核对的材料 |
| --- | --- |
| OpenArm 插管 | [历次成绩、判据和新复测的两张原始末帧](placetube.md) · [同一回合的抓取、下插与松手](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/projects/placetube/README.md) |
| 真机点云 | [两回合基座重建、四路静止采集与侧机检出](pointcloud.md) · [旋转查看两帧点云](https://wuhongwei-szu.github.io/wuhongwei-szu/p/pointcloud/#cloud) |
| OpenArm 插销 | [本人实现的 VR 控制与持久采集](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/4eeb205e369ea8c9fb63c829233709eb488d0d16) · [求解器设置与实参记录](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/97a2c6bffc209c7b6d26dcb2f3489d805f2c7f15) · [逆序回合恢复测试](https://github.com/wuhongwei-szu/AIRSEAI-2.0/blob/personal/blindpeg-vr/tests/test_collection_recovery.py) · [左右臂工况与实图](https://wuhongwei-szu.github.io/wuhongwei-szu/p/blindpeg/) |
| StackCube 与 PiPER | [叠方块的示范重定向、撤离原帧和误差](https://wuhongwei-szu.github.io/wuhongwei-szu/p/stackcube/) · [双目、指腹反馈与 48 组对照](https://wuhongwei-szu.github.io/wuhongwei-szu/p/piper/) |
| T800 与 G1 | [实跑视频和逐动作结果](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/docs/results.md) · [G1 回放验收程序](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/tree/main/code/pipeline) · [实际训练曲线与配置](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/docs/training.md) · [适配运动先验的本人提交](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/commit/f8e8b57902222ff81925208723b912ff72696a05) |
| 建筑碳查询 | [查询规模、多模型对照、同底座训练与原始结果图](lca.md) · [28,615 页对照与六轮定位计时](lca.md#表格定位的速度与一致性) |
| 救援车、运载车与 Arduino | [救援车实物与 CAD](https://wuhongwei-szu.github.io/wuhongwei-szu/p/rescue/) · [冬令营总装和槽口滑杆夹爪设计](https://wuhongwei-szu.github.io/wuhongwei-szu/p/winter/) · [Arduino 整车与装配](https://wuhongwei-szu.github.io/wuhongwei-szu/p/arduino/) |
| 菜问 | 第九届全国大学生嵌入式芯片与系统设计竞赛芯片应用赛道，深圳大学“AI在细盐前”队获南部赛区三等奖。组委会名单第 14 页列有作品编号 12819。[组委会公告与名单附件](https://www.socchina.net/wx/details?id=719820b444d04247914b0757007028dc&value=3) |
| 增材制造 | 个人获奖证书记载第十九届“高教杯”机械类增材制造赛道二等奖。同期决赛产品说明书由两名选手署名，收录 Gyroid 晶格设计及装配样件。[深圳大学赛事说明](https://ce.szu.edu.cn/info/4601/63131.htm) · [设计原图](https://wuhongwei-szu.github.io/wuhongwei-szu/p/gyroid/) |
| 精擎智造 | 项目分工表列明我负责整理已有设计、样机、实验、论文和专利，交付件为《精擎智造现有研究成果汇总》。[项目与交付规模](https://wuhongwei-szu.github.io/wuhongwei-szu/p/optics/) |
| 开源软件 | [Orby 稳定版](https://github.com/wuhongwei-szu/orby/releases/tag/v0.3.1) · [Big Fish Terminal 安装器与主题](https://github.com/wuhongwei-szu/big-fish-terminal) · [DeepSeek Balance Widget 代码与构建](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget) |

## 查看开源工具的失败恢复测试

- **Orby**　[并发保存与写入中断](https://github.com/wuhongwei-szu/orby/blob/main/tests/test_state_files.py) · [Windows 自动测试](https://github.com/wuhongwei-szu/orby/actions/runs/48998442430)
- **Big Fish Terminal**　[模拟第三个文件写入失败和安装期间的用户编辑](https://github.com/wuhongwei-szu/big-fish-terminal/blob/main/tests/test_install.py)
- **DeepSeek Balance Widget**　[月度重算、缓存占用与重试](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget/blob/main/tests/UsageTests.cs) · [Windows 构建与测试](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget/actions/runs/48997502890)

## 私有源码、模型和恢复包（需相应仓库权限）

| 方向 | 已归档内容 |
| --- | --- |
| OpenArm 三项操作 | [复跑入口与固定版本](https://github.com/wuhongwei-szu/airseai-lab/blob/1ffc2cbd9c097dcb37555cc9c622bd3789a780ac/MY_EXPERIMENTS.md) · [PlaceTube 两阶段策略与示范](https://github.com/wuhongwei-szu/airseai-lab/releases/tag/placetube-rgb-stock-c-v1) · [BlindPeg 左右臂 ACT 与训练数据](https://github.com/wuhongwei-szu/airseai-lab/releases/tag/blindpeg-act-evidence-v1) · [StackCube 示范、三摄 ACT、BC 与 PPO 检查点](https://github.com/wuhongwei-szu/airseai-lab/releases/tag/stackcube-reproduction-v1) |
| 人形运动 | [源码、参考动作、选定检查点及回放验收](https://github.com/wuhongwei-szu/humanoid-robotics-reproduction/releases/tag/restore-20261004-walk12) · [T800 行走项目](https://github.com/wuhongwei-szu/smp-t800-locomotion) |
| 建筑碳查询 | [LCA 源码与实验](https://github.com/wuhongwei-szu/LCA-agentRL) · [v7、v10 LoRA 与恢复说明](https://github.com/wuhongwei-szu/LCA-agentRL/releases/tag/lca-gwp-lora-v7-v10-archive-v1) |
| 动态插销与实物硬件 | [PiPER 自由孔座源码、资产版本与测量](https://github.com/wuhongwei-szu/dynamic-peg-in-hole) · [RDK X5、STM32、Arduino 与 STEP 文件](https://github.com/wuhongwei-szu/robot-hardware-reproduction) |

## 更新作品集

项目名称、描述和媒体路径集中在 [catalog.json](../catalog.json)。修改后执行 `python -B build.py` 更新个人主页 README、首页和项目页，执行 `python -B build.py --check` 检查生成结果。`python -B -m unittest` 会继续核对本地链接、实验分组、角点统计和步态记录。步态播放器的数据来自运动仓库的 `python scripts/check_replays.py --export playback.json`，将输出保存为本站的 `assets/t800.json`。

[中文简历](../resume.html)与[英文简历](../resume-en.html)共用[排版样式](../assets/resume.css)。用 Chrome 打印为 A4，开启背景图形并关闭页眉和页脚，分别保存为 `resume.pdf` 和 `resume-en.pdf`。
