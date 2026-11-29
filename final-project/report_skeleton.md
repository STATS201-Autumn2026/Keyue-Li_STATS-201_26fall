# 北京城市内涝风险预测与积水点治理效果评估

STATS 201 Progress Report（完整草稿，2026-11-29 反馈稿 / 2026-12-06 正式稿）
作者：Rico | GitHub: https://github.com/COURSE_ORG/YOUR_REPOSITORY 【待填，含 commit/tag】| Hugging Face: https://huggingface.co/datasets/COURSE_ORG/YOUR_DATASET 【待填，含 revision】

Submitted to STATS 201 Introduction to Machine Learning for Social Science, instructed by Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.

---

## 第 1 页 · 问题与贡献（Question and Contribution）

**研究问题**：北京哪些 1 km 网格在强降雨下更容易发生城市内涝？北京市水务局历年"积水点治理"专项行动是否因果性地降低了治理点位的再积水风险？

**动机**：北京"7·21"特大暴雨（2012）造成 79 人遇难，城市内涝是超大城市韧性治理的核心议题。北京市水务局自 2022 年起向社会公开发布内涝风险地图，包括 139 个典型历史积水点、244 座下凹式立交桥、64 个内涝风险点模拟名单，但这些信息只以图片形式存在，从未被结构化为可复用的研究数据。

**贡献**：
1. 数据贡献：将北京市水务局官方内涝风险地图（2022 版）中的 139 个典型积水点与 64 个内涝风险点逐一数字化、地理编码，形成首个公开可复用的北京内涝标签数据集（139/139 编码成功）。
2. 方法贡献：在全市 18187 个 1 km 网格上构建地形、土地覆盖、下立交设施三类特征，用留一区空间交叉验证（LODO-CV）训练并评估内涝风险预测模型，避免空间自相关带来的乐观偏差。
3. 独立验证：用未参与训练的官方 64 个内涝风险点（水动力模型模拟名单）作为外部验证集，检验预测结果是否对应官方工程判断。
4. 因果设计：利用北京市水务局年度"积水点治理"专项行动的交错推进，设计交错 DiD（Callaway–Sant'Anna）评估治理的因果效应。

**最接近的工作**：PeerJ 发表的北京内涝易发性制图研究（以采样点 + 机器学习绘制风险图）。本研究与其区别：标签全部来自政府官方台账而非野外采样；增加官方独立名单验证；并新增治理效果的因果推断组件。

**图 1（本页配图）**：北京 1 km 网格内涝风险分类图（figures/risk_class_map.png）。

## 第 2 页 · 数据与测量（Data and Measurement）

**分析单元**：北京市域 1 km × 1 km 网格，共 18187 个（UTM Zone 50N）。每条记录为一个网格。

| 数据 | 来源 | 分辨率 | 派生特征 |
|---|---|---|---|
| 16 区行政边界 | 公开 GeoJSON（DataV） | 区 | CV 分组 |
| 高程 Copernicus GLO-90 DEM | ESA/Copernicus | 90 m | elev_mean, elev_min, elev_std, slope_mean |
| 土地覆盖 ESA WorldCover 2021 | ESA | 10 m | built_share, water_share, dist_water_* |
| 隧道/下立交 | OpenStreetMap | 线段，2973 条 | dist_underpass_min, n_underpass |
| 主干道路网 | OpenStreetMap | 线段，34115 条 | dist_road_min, road_len_km |
| 139 个典型历史积水点 | 北京市水务局 2022 版内涝风险地图 | 点 | 正样本标签 |
| 64 个内涝风险点 | 同上（模型模拟名单） | 点 | 独立验证集 |

**标签构造**：139 个积水点经 Photon 地理编码（139/139 成功）后落入网格，含积水点的网格记为正样本（91 个网格；部分点同格），其余为负样本，训练池 17692 格。5 个跨区界桥梁点（菜户营桥、分钟寺桥、安华桥、南沙窝桥、莲花桥）坐标无误但落在区界上，按桥体主体所在区归类。

**测量适配性**：官方积水点台账是政府防汛工作对象，测量的是"被政府确认的内涝发生地"，与"市民感受到的内涝"存在口径差异；名单主要覆盖中心城区、城市副中心与回天地区，郊区无标签，模型对郊区的预测属于外推。此局限在第 4 页讨论。

**因果组件数据**：北京市水务局年度积水点治理通报（如 2021 年治理一亩园、丰裕铁路桥、丰台西站铁路桥、育知东路铁路桥；海淀区 2023 年治理 19 处），治理点位均在 139 名单内。结果变量设计：治理后该点位是否再从后续年度官方名单/通报中消失。

**图 2（本页配图）**：特征重要性图（figures/feature_importance.png）。

## 第 3 页 · 方法与评估（Method and Evaluation）

**预测模型**：Logistic 回归基线 vs 梯度提升树（GBM）。内涝是稀有事件（正样本率约 0.5%），模型选择以 PR-AUC 为准，AUC 仅作参考。

**评估设计**：留一区空间交叉验证（LODO-CV，10 折），每次留出一个行政区的全部网格作测试，检验模型的空间外推能力。这是对"预测地图"类主张合适的检验：随机 CV 会因相邻网格特征高度相关而系统性高估精度。

**独立验证**：官方 64 个内涝风险点（水动力模型模拟名单，未参与训练）中 58 个名称匹配成功，比较其所在网格的预测风险与全市背景的差异（Mann–Whitney U 检验）。

**因果方法（设计）**：交错 DiD（csdid, Callaway–Sant'Anna 2021）。处理时点为点位完成治理的年份；对照组为尚未治理的名单内点位；平行趋势用治理前名单共现情况做事件研究检验。草稿阶段呈现设计与描述性证据，正式稿视数据可得性决定是否估计。

**图 3（本页配图）**：连续风险预测图（figures/risk_continuous_map.png，英文版 risk_continuous_map_en.png）。

## 第 4 页 · 初步发现与反馈回应（Initial Findings and Response to Feedback）

**初步发现**：
1. LODO-CV：Logistic AUC 0.860 / PR-AUC 0.197；GBM AUC 0.912 / PR-AUC 0.490。按 PR-AUC 选 GBM 为最终模型。加入主干道路网特征后 GBM 的 AUC 从 0.844 提升到 0.912，PR-AUC 从 0.355 提升到 0.490。
2. 独立验证：58 个官方风险点所在网格的预测风险均值 0.742，全市背景均值 0.001，Mann–Whitney U 检验 p = 3.79e-30。开源特征训练的模型与官方水动力模拟名单高度一致，说明公开数据可以复现官方风险判断的核心空间格局。
3. 特征重要性：建成区占比（built_share）主导（0.97），其次是网格内主干道总长 road_len_km（0.50）与平均坡度 slope_mean（0.50），再次是到下凹桥/隧道的距离 dist_underpass_min（0.22）。路网特征对模型有实质贡献，与内涝沿道路及下凹路段发生的机理一致。
4. 风险空间格局：高风险网格（364 格）集中于城六区与回天地区，与 139 个历史积水点分布吻合；山区网格几乎全部为低风险，符合地形直觉。

**局限**：标签集中于中心城区，郊区预测为外推；1 km 网格会抹平 micro-topography；139 名单是"典型"点位而非全量发生记录。

**反馈后的一处修改**：上海阶段曾用媒体汇编的积水事件作标签（约 40 点，reporting bias 严重）；根据 workshop 反馈改用官方台账数字化，正样本增加到 91 格且有了独立验证集，模型可信度显著提高。

**留给 Week 6 课堂的一个问题**：治理点位的"结果变量"用"是否从后续官方名单消失"来测量，存在治理后监测口径变化的担忧；这种基于行政名单更新的结果变量在 DiD 中如何做测量误差的敏感性分析？

---

## 作者说明（Author Notes）

**致谢**：【待填：感谢 workshop 同学与老师的反馈；提名前先征得同意】

**贡献声明（CRediT）**：Rico（单人项目）：Conceptualization, Data curation, Methodology, Software, Validation, Visualization, Writing。作者本人确认并批准提交。

**学术诚信声明**：I affirm that I produced and verified this work, credited all sources and contributions, and followed the course requirements for academic integrity, AI use, and data use.

## 参考文献（References）

- 北京市水务局（2022）。北京市城市内涝风险地图（2022 版）。
- Callaway, B., & Sant'Anna, P. (2021). Difference-in-differences with multiple time periods. Journal of Econometrics.
- ESA WorldCover 2021; Copernicus GLO-90 DEM; OpenStreetMap contributors.
- 【补：PeerJ 北京内涝制图论文完整引用】

## 免责声明与 Responsible AI and Open Science 声明

本报告为课程项目，不构成工程防汛依据。数据均为公开来源或官方公开发布信息；OSM 数据遵循 ODbL。项目特有风险：官方名单的发布口径可能随年份变化，检查方法为逐年对照水务局通报原文。复现路径：GitHub 仓库含 setup 与 rerun 说明，预期输出为 figures/ 下三张图与 model_metrics.csv。

**GenAI 披露**：【按课程 syllabus 的 Human-Only 默认如实填写。若老师未授权例外，写 "I did not use generative AI in preparing this submission"；若获授权，写明工具与用途。Rico 自行确认】

## 附录 A · 项目流程图（Cheat Sheet）

【待嵌入 draw.io/Excalidraw 导出图 + 图注 + 可编辑源的 GitHub 完整 URL】
流程：问题（哪里内涝/治理是否有效）→ 数据与测量（1 km 网格单元；官方 139 点标签；DEM/WorldCover/OSM 特征）→ 方法（GBM + LODO-CV；csdid 交错 DiD 设计）→ 评估（PR-AUC 主指标；官方 64 点独立验证）→ 证据（AUC 0.912，p=3.79e-30）→ 修订（媒体标签→官方台账；加入路网特征）。标注：单元=1 km 网格；关键变量=built_share、road_len_km、dist_underpass_min，标签=官方积水点；假设=标签代表真实内涝分布；比较=Logistic vs GBM、预测 vs 官方名单。

## 附录 B · 未来研究路线图（Roadmap）

方法定位：预测型问题选 GBM 是因其在稀有事件下的 PR-AUC 优势；数据目前支持"空间格局"主张，尚不支持"个体点位逐年风险"主张。

可复用贡献：官方风险地图数字化的 139+64 点数据集（HF 发布）。主要局限驱动的后续方向：郊区无标签。

六个方向（每条含问题、数据/设计、可信检验；均为 proposed）：
1. 数据与测量：郊区标签空白 → 申请水务局分区积水台账 + 12345 市民积水投诉数据；检验：与官方名单的重合率。
2. 解释：为什么下立交密度预测力高 → 加入管网密度、不透水率分解机制；检验：SHAP 交互分析。
3. 预测：事件级预测 → 接入逐小时降雨栅格（CMFD）做动态风险；检验：留出某次暴雨事件做时间外推测试。
4. 因果推断：治理是否减少再积水 → 交错 DiD，结果为"是否从后续名单消失"；检验：事件研究平行趋势 + 安慰剂时点。
5. 优化：有限治理预算如何分配 → 以预测风险 × 人口暴露排序治理优先级；检验：与实际治理名单的排序一致性。
6. 前沿方法：图神经网络利用空间邻接关系 → 网格建图，GNN 半监督分类；检验：与 GBM 在同一 LODO-CV 下比较。

上海备选方向（已完成的 9183 网格 v1 模型与 66 小区 DiD 素材保留在仓库 shanghai_flood/ 分支，可作为方法迁移验证）；算力中心方向（数据中心选址与能耗）作为另一备选记录。
