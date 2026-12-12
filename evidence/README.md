# 项目笔记和复跑方法

[回到项目集](https://wuhongwei-szu.github.io/wuhongwei-szu/) · [项目代码与主页](../README.md)

## 可复算的实验

在本仓库根目录运行以下命令，只需 Python 3.10 或更高版本的标准库。

```bash
python evidence/placetube.py
python evidence/placetube_clearance.py
python evidence/boards.py
python evidence/depth_tiles.py
```

- **双臂插管**　[150 条事件记录](placetube.csv)包含同一批摆位的 B/C 各 50 条以及独立 C 的 50 条。[脚本](placetube.py)按事件顺序复算完整放管，分别得到 37/50、45/50、38/50。[末帧重算](placetube_clearance.py)解释为什么最后一批放稳 38 次，其中只有 16 次横向净空也达标。
- **管架深度**　[两路分区计数](depth_tiles.csv)保留三种标注范围。[程序](depth_tiles.py)逐格核对覆盖数量并汇总。也可以[缩小轮廓比较缺口](https://wuhongwei-szu.github.io/wuhongwei-szu/p/pointcloud/#depth)。
- **侧机检出**　[421 帧检测记录](boards.csv)按画面区域保留定位和角点状态。[脚本](boards.py)统计桌面、右侧和左侧完整检出，依次为 60/421、20/421、0/421。
- **人形步态**　[独立运动仓库](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio#从原始轨迹复算三个回放)保留了 2,500 个控制步的原始记录。在该仓库运行 `python scripts/check_replays.py`，可重算指令方向速度和足底接触指标。
- **路径跟踪**　[切换初态和方向](https://wuhongwei-szu.github.io/wuhongwei-szu/p/t800/#routes)查看 T800 的两组走法对照。[先用 40 次检查按时转弯和按位置纠偏](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/tree/main/evidence/route-eval)，[再换 20 组初始状态，比较 80 次转弯时机](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/tree/main/evidence/preview-eval)。超时和提前结束都计入。
- **全身动作**　[G1 和 T800 的三条回放](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/tree/main/evidence/tracking)还原挥拍换脚、抬腿和转身时的误差，区分指令缓存与动作完成后的参考帧。

## 项目资料

| 项目 | 可以直接核对的材料 |
| --- | --- |
| OpenArm 插管 | [历次成绩、判据和新复测的两张原始末帧](placetube.md) · [同一回合的抓取、下插与松手](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/projects/placetube/README.md) |
| 真机点云 | [两回合基座重建、管架深度覆盖与棋盘格检出](pointcloud.md) · [旋转查看两帧点云](https://wuhongwei-szu.github.io/wuhongwei-szu/p/pointcloud/#cloud) |
| OpenArm 插销 | [两项回放的逐步对照图](../assets/openarm-checks.png) · [VR 控制与持久采集](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/4eeb205e369ea8c9fb63c829233709eb488d0d16) · [求解器设置与实参记录](https://github.com/wuhongwei-szu/AIRSEAI-2.0/commit/97a2c6bffc209c7b6d26dcb2f3489d805f2c7f15) · [逆序回合恢复测试](https://github.com/wuhongwei-szu/AIRSEAI-2.0/blob/personal/blindpeg-vr/tests/test_collection_recovery.py) · [左右臂工况与实图](https://wuhongwei-szu.github.io/wuhongwei-szu/p/blindpeg/) |
| StackCube 与 PiPER | [第六个动作与延后切换](stackcube.md) · [叠方块的示范重定向、撤离原帧和误差](https://wuhongwei-szu.github.io/wuhongwei-szu/p/stackcube/) · [双目、指腹反馈与 48 组对照](https://wuhongwei-szu.github.io/wuhongwei-szu/p/piper/) |
| T800 与 G1 | [实跑视频和逐动作结果](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/docs/results.md) · [G1 回放验收程序](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/tree/main/code/pipeline) · [实际训练曲线与配置](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/blob/main/docs/training.md) · [适配运动先验的本人提交](https://github.com/wuhongwei-szu/humanoid-robotics-portfolio/commit/f8e8b57902222ff81925208723b912ff72696a05) |
| 建筑碳查询 | [查询规模、多模型对照、同底座训练与原始结果图](lca.md) · [28,615 页对照与六轮定位计时](lca.md#表格定位的速度与一致性) |
| 救援车、运载车与 Arduino | [救援车实物与 CAD](https://wuhongwei-szu.github.io/wuhongwei-szu/p/rescue/) · [冬令营总装和槽口滑杆夹爪设计](https://wuhongwei-szu.github.io/wuhongwei-szu/p/winter/) · [Arduino 整车与装配](https://wuhongwei-szu.github.io/wuhongwei-szu/p/arduino/) |
| 菜问 | [两版后盖的剖面对照](https://wuhongwei-szu.github.io/wuhongwei-szu/p/caiwen/#fit) · [装配检查程序](cover_fit.py) · [三组测量结果](cover_fit.json)。第九届全国大学生嵌入式芯片与系统设计竞赛芯片应用赛道，深圳大学“AI在细盐前”队获南部赛区三等奖。组委会名单第 14 页列有作品编号 12819。[组委会公告与名单附件](https://www.socchina.net/wx/details?id=719820b444d04247914b0757007028dc&value=3) |
| 增材制造 | 个人获奖证书记载第十九届“高教杯”机械类增材制造赛道二等奖。同期决赛产品说明书由两名选手署名，收录 Gyroid 晶格设计及装配样件。[深圳大学赛事说明](https://ce.szu.edu.cn/info/4601/63131.htm) · [设计原图](https://wuhongwei-szu.github.io/wuhongwei-szu/p/gyroid/) |
| 精擎智造 | 项目分工表列明我负责整理已有设计、样机、实验、论文和专利，交付件为《精擎智造现有研究成果汇总》。[项目与交付规模](https://wuhongwei-szu.github.io/wuhongwei-szu/p/optics/) |
| 开源软件 | [Orby 稳定版](https://github.com/wuhongwei-szu/orby/releases/tag/v0.3.1) · [Big Fish Terminal 安装器与主题](https://github.com/wuhongwei-szu/big-fish-terminal) · [DeepSeek Balance Widget 代码与构建](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget) |

## 小工具遇到错误时怎么办

- **Orby**　[晚到的偏好消息](https://wuhongwei-szu.github.io/wuhongwei-szu/p/orby/#memory)使用[合成消息记录](orby-demo.json)。在 [Orby 仓库](https://github.com/wuhongwei-szu/orby)中执行 `python -X utf8 -B scripts/replay_memory.py --json` 可在临时数据库中重现这六步。另见[并发保存与写入中断](https://github.com/wuhongwei-szu/orby/blob/main/tests/test_state_files.py) · [Windows 自动测试](https://github.com/wuhongwei-szu/orby/actions/runs/49030974146)
- **Big Fish Terminal**　[模拟第三个文件写入失败和安装期间的用户编辑](https://github.com/wuhongwei-szu/big-fish-terminal/blob/main/tests/test_install.py)
- **DeepSeek Balance Widget**　[月度重算、缓存占用与重试](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget/blob/main/tests/UsageTests.cs) · [Windows 构建与测试](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget/actions/runs/48997502890)

## 仿真对照与实物记录

- [PiPER 插销](piper.md)　同一批摆位四种方法，分别统计真正触底、接触后没到底和未下插。腕力单独比较。
- [三台小车](hardware.md)　把原程序放回电脑上，检查红外循迹的终点动作、视觉取放顺序和串口一致性。

## 复核调料盒后盖

[两张结构图和剖面](https://wuhongwei-szu.github.io/wuhongwei-szu/p/caiwen/#fit)比较的是同一只 8 月底座，搭配 6 月后盖、平移后的 6 月后盖以及 8 月后盖。旧盖原位与底座相交 54.76 mm³。把一端移齐后，另一端差 13 mm。8 月盖的两个实体都计入了检查，两端齐平，没有体积重叠。

[检查程序](cover_fit.py)用三维求交和从底座扣掉后盖两种运算交叉核对体积。另有一套[合成零件测试](test_cover_fit.py)，设定了一个 24 mm³ 的重叠和一次只接触表面的装配。安装 Gmsh 4.15.2 后，在仓库根目录运行 `python -m unittest evidence.test_cover_fit` 即可复测合成件。团队的 STEP 原图留在本地，本站保留[三组读数](cover_fit.json)。

## 怎么更新这个站点

项目名称、描述和媒体路径集中在 [catalog.json](../catalog.json)。修改后执行 `python -B build.py` 更新个人主页 README、首页和项目页，执行 `python -B build.py --check` 检查生成结果。`python -B -m unittest` 会继续核对本地链接、实验分组、角点统计和步态记录。步态播放器的数据来自运动仓库的 `python scripts/check_replays.py --foot-speeds --export playback.json`，将输出保存为本站的 `assets/t800.json`。方形路线播放器读取运动仓库的 `evidence/route-eval/routes.json` 和 `evidence/preview-eval/routes.json`，分别对应本站的 `assets/routes.json` 和 `assets/preview-routes.json`。
