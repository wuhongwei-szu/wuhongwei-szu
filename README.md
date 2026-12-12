# 你好，我是吴鸿威 👋

我在深圳大学学工程力学。最近在折腾双臂装配、人形机器人和点云，也写一些自己每天会用的小工具。这里收着我和朋友们做过的项目，有仿真回放、实物照片，也有踩过的坑。

**[逛逛我的项目集 ↗](https://wuhongwei-szu.github.io/wuhongwei-szu/)**　·　[按方向找项目](https://wuhongwei-szu.github.io/wuhongwei-szu/#projects)　·　[代码、数据和实验记录](evidence/README.md)

[![PlaceTube 仿真回放，机身相机和两只手腕的视角同步播放](assets/placetube-071.gif)](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/#replay)

这段是 **[PlaceTube](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/)**。机器人要把一根 28 mm 的管放进 30 mm 的方孔，居中时每边只剩 1 mm。我分别适配了抓取和搬运策略，快到孔口时再让左腕相机换个角度看。换一批摆位试，**38/50** 次放稳了。再要求管子最后的姿态和孔壁间隙也合格，还有 **16/50** 次。[切换判据看看差在哪儿 →](https://wuhongwei-szu.github.io/wuhongwei-szu/p/placetube/#trials)

## 机器人

- [T800 行走和转向](https://wuhongwei-szu.github.io/wuhongwei-szu/p/t800/#replay)　换方向的时候，脚到底在迈步还是在滑？我把指令、实测速度和两只脚的接触状态放到了同一条时间轴上。
- [真机相机和点云](https://wuhongwei-szu.github.io/wuhongwei-szu/p/pointcloud/#cloud)　从基座深度图重建桌面，再接了一台侧面相机，逐帧检查它能看清哪块棋盘。
- [BlindPeg](https://wuhongwei-szu.github.io/wuhongwei-szu/p/blindpeg/)、[PiPER 插销](https://wuhongwei-szu.github.io/wuhongwei-szu/p/piper/) 和 [StackCube](https://wuhongwei-szu.github.io/wuhongwei-szu/p/stackcube/)　我用这几个任务试过遥操作、模仿学习、双目定位和指腹受力纠偏。
- [G1 羽毛球动作](https://wuhongwei-szu.github.io/wuhongwei-szu/p/g1/)、[T800 庆祝动作](https://wuhongwei-szu.github.io/wuhongwei-szu/p/celebration/) 和 [出拳与转身](https://wuhongwei-szu.github.io/wuhongwei-szu/p/punch/)　从视频和参考动作出发，看看机器人能跟到哪一帧。

## 机器人之外

- [LCA Agent](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/#example)　做建材碳数据查询。换一块不同厚度的石膏板，答案和引用的表格都要跟着变。
- 我也做过[救援机器人](https://wuhongwei-szu.github.io/wuhongwei-szu/p/rescue/)、[视觉运载小车](https://wuhongwei-szu.github.io/wuhongwei-szu/p/winter/)、[红外循迹搬运车](https://wuhongwei-szu.github.io/wuhongwei-szu/p/arduino/)和[菜问](https://wuhongwei-szu.github.io/wuhongwei-szu/p/caiwen/)。页面里留了实物、装配和调试记录。
- 机械设计这边有[增材制造比赛做的 Gyroid 晶格护颈枕](https://wuhongwei-szu.github.io/wuhongwei-szu/p/gyroid/)，还有[精密模压项目的资料整理](https://wuhongwei-szu.github.io/wuhongwei-szu/p/optics/)。

## 自己也在用的小工具

- [Orby](https://github.com/wuhongwei-szu/orby)　能收语音、记偏好、发提醒的微信助手。
- [Big Fish Terminal](https://github.com/wuhongwei-szu/big-fish-terminal)　给 Windows Terminal 做的鲸鱼主题，连提示符和安装器一起打包。
- [DeepSeek Balance Widget](https://github.com/wuhongwei-szu/DeepSeekBalanceWidget)　在桌面上看余额和用量，按月补齐历史记录。
