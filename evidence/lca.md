# 从物料匹配到建材碳数据溯源

## AAAI 2027 · [AI for Social Impact](https://aaai.org/conference/aaai/aaai-27/aisi-call/) · 已录用

**Auditable BOM-to-LCA Matching: Separating Retrieval, Policy, and Feedback in Carbon-Disclosure Pipelines**<br>
Kaiqi Huang, Yizhang Zhou, **Hongwei Wu**, Bin Chen, Wei W. Xing

作为第三作者，我复现了 Entity Linking、Parakeet、Flamingo 和 CaML 四种基线，比较物料清单在 ecoinvent 与环境产品声明目录中的匹配结果，归纳行业代号、缩写及描述粒度不同引起的误配。上方链接为会议分轨说明。

## 后续项目 · LCA Agent

在物料匹配实验中，选对条目是第一步。真正用到一个碳排数值时，还需要选对产品版本、厚度、单位和原文单元格。下面的检索规模、评分器测试和模型实验均来自后续智能体项目。

我把用户给出的材料规格、环境产品声明（EPD）中的产品与单位、A1–A3 阶段的全球变暖潜势和原文引用连到一起。检索语料有 **1,528 份声明、28,615 页**。用户补充规格时，系统重新检查声明版本、指标行和结果单元。

## 厚度怎么改变引用

同一份 GIB® 石膏板环境产品声明 S-P-01000（v2.2）把 10 mm 和 13 mm 的 Standard 规格列在不同组。取 1 m²、生产阶段 A1–A3、总全球变暖潜势，两个结果分别为 1.20 和 1.68 kg CO₂ eq。可以在[项目页切换厚度](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/#example)，直接打开原件的[第 20 页](https://epd-australasia.com/wp-content/uploads/2018/05/SP01000-Winstone-Wallboards-EPD-GIB_vNov23.pdf#page=20)或[第 40 页](https://epd-australasia.com/wp-content/uploads/2018/05/SP01000-Winstone-Wallboards-EPD-GIB_vNov23.pdf#page=40)。这是公开声明的查表示例。

## 如何验收评分器

我在 93 份 PDF、162 道题上预设了 1,033 个受控输出，逐个检查评分器能否区分数值、引用、计算角色与交付结果。整个测试不调用模型。

| 检查项 | 实际结果 |
| --- | --- |
| 原始正确输出 | 162/162 通过 |
| 必需证据缺失、真实错格、输入角色互换或错算 | 162 + 161 + 75 + 75，共检出 473/473 |
| 合法可选引用和等价公式 | 160 + 75，共误拒 0/235 |
| 未知单元格、真实但未标注单元格 | 162/162、1/1 未通过完整交付 |

![161 对固定数字、替换证据的受控对照](../assets/lca-evidence.png)

在 161 对结果中，两组的数字都通过。把原始证据替换成真实但不适用的表格单元后，完整交付从 161/161 降到 0/161。

## 原文查询

同一查询流程、工具与预算下，使用 8 个请求、9 个目标版本评测。其中 6 个请求可直接完成，8 个目标版本需要取回数值。

![多模型实际查询汇总](../assets/lca-evaluation.png)

| 模型 | 正确直接完成 | 正确原值 | 全部引文用途成立 |
| --- | --- | --- | --- |
| DeepSeek Flash | 6/6 个可直答请求 | 8/8 个需取值版本 | 8/8 个需取值版本 |
| GLM-4-Flash-250414 | 0/6 | 0/8 | 0/8 |

## 我的工作

我建立固定文本的 162 题选证评测，开发 PDF 检索、查页读表、请求评分和逐引文复核，并把真实工具交互转为 Qwen3.5-9B 的训练前缀。在短引用接口的同题对照中，未训练底座正确直接完成 0/6，v7 SFT 完成 2/6。v10 以 19 条完整教师轨迹构成 82 个动作前缀，完成全部 82 次训练更新。检索规模、系统测试和同底座微调各按原实验计算。

[项目展示](https://wuhongwei-szu.github.io/wuhongwei-szu/p/lca/) · [团队合入的查询和评测实现（项目权限）](https://github.com/IceLab-JCIE/LCA08-Agent4LCA/pull/22) · [个人模型归档（项目权限）](https://github.com/wuhongwei-szu/LCA-agentRL/releases/tag/lca-gwp-lora-v7-v10-archive-v1)
