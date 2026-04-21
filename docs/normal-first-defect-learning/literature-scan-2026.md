# 近期论文检索：Normal-First + Pseudo Label + YOLO 闭环

检索日期：2026-04-21

## 1. 结论摘要

目前没有看到大量论文完整覆盖下面这条工业闭环：

```text
OK 样本建模
  ↓
PatchCore/EfficientAD 发现异常
  ↓
异常热力图转 ROI/box/mask
  ↓
人工或小模型复核 OK/NG/uncertain
  ↓
确认 NG 生成 YOLO/YOLO-seg 训练集
  ↓
YOLO 学已知缺陷，异常检测继续兜底未知缺陷
  ↓
线上持续回流
```

但这条路线的关键子环节都有论文支撑，并且 2026 年已经出现非常接近的工作：使用 PatchCore 改进模型生成伪标签，再训练 YOLO 类检测器检测透明部件微小缺陷。

因此，当前方案不应包装成“发明了 PatchCore + YOLO”，而应包装成：

> 面向真实工业缺陷样本稀缺场景的 normal-first 数据闭环系统，把异常检测、伪标签生成、人工/小模型复核、监督检测器训练和线上未知异常兜底整合到一个可执行流程里。

## 2. 最接近的近期论文

### 2.1 A Two-Stage Detection Method for Tiny Defects in Transparent Components Based on Pseudo-label Generation

- 年份：2026
- 期刊：IEEE Sensors Journal
- DOI：10.1109/JSEN.2026.3651494
- 链接：https://eurekamag.com/research/102/892/102892721.php

核心做法：

- 针对透明部件微小缺陷。
- 第一阶段使用改进 PatchCore-PBA 和伪标签挖掘策略。
- 通过 ATS-RPN 获取高质量伪标签。
- 第二阶段训练 YOLO-ML 检测多尺度微小缺陷。
- 建立 LENS-DET 数据集。
- 声称不需要人工标注，并兼顾精度和速度。

与我们方案的关系：

- 很接近“PatchCore → 伪标签 → YOLO”的主线。
- 但它更像单一产品/单一任务论文，不是跨行业的工业数据闭环。
- 它没有突出 OK/NG/uncertain 人机复核、小模型过滤、未知异常长期兜底和客户试点流程。

对我们的启发：

- 证明 PatchCore 生成伪标签再训练 YOLO 是可发表、可验证的路线。
- 后续可以重点研究伪标签质量控制，而不是只改 YOLO 模块。

### 2.2 From Anomaly Detection to Defect Classification

- 年份：2024
- 期刊：Sensors
- DOI：10.3390/s24020429
- 链接：https://www.mdpi.com/1424-8220/24/2/429

核心做法：

- 先用 autoencoder 做异常检测。
- 对异常差异区域做 DBSCAN 聚类。
- 根据聚类结果生成 ROI。
- 用预训练 Xception 对 ROI 做分类。
- 在齿轮图像上验证。

与我们方案的关系：

- 支撑“异常检测 → ROI 生成 → 小模型/分类器判断”的中间层。
- 它不是 PatchCore + YOLO，但方法论非常接近。
- 论文也明确讨论了标准检测器在随机缺陷模式上的不足。

对我们的启发：

- 小模型并不是多余模块，它可以作为 anomaly map 到监督标签之间的质量过滤器。
- ROI 生成和复核统计可以成为方案的技术核心。

### 2.3 ISP-AD: A Large-Scale Real-World Dataset for Advancing Industrial Anomaly Detection with Synthetic and Real Defects

- 年份：2025 preprint / 2026 Journal of Intelligent Manufacturing
- DOI：10.1007/s10845-025-02778-z
- 链接：https://link.springer.com/article/10.1007/s10845-025-02778-z

核心观点：

- 现有工业异常检测数据集往往拍摄条件过于理想。
- 真实工业场景存在复杂缺陷、弱对比、小缺陷和不完美成像。
- 数据集包含真实缺陷和合成缺陷，支持无监督、自监督、监督方法评估。

与我们方案的关系：

- 支撑“只在公开 benchmark 上跑高分不代表能真实落地”的判断。
- 支撑混合训练策略：合成缺陷 + 真实缺陷 + 弱标签。

对我们的启发：

- 客户试点必须记录成像条件和真实误报/漏报，不要只报 AUROC。
- 后续可以把客户数据沉淀为行业私有 benchmark。

### 2.4 The MVTec AD 2 Dataset: Advanced Scenarios for Unsupervised Anomaly Detection

- 年份：2026
- 期刊：International Journal of Computer Vision
- DOI：10.1007/s11263-026-02743-0
- 链接：https://link.springer.com/article/10.1007/s11263-026-02743-0

核心观点：

- 旧 MVTec AD / VisA 等 benchmark 已经趋近饱和。
- 新数据集加入透明物体、反光物体、暗场/背光、多光照变化、高正常变化、小缺陷等真实工业难点。
- 8 个 SOTA 方法在新 benchmark 上平均 AU-PRO 仍低于 60%。

与我们方案的关系：

- 强力支撑“主流模型不能很好适配真实工业场景”。
- 支撑多光照、多工况、数据漂移验证的必要性。

对我们的启发：

- 客户试点不能只做单一光照、单一批次。
- 方案要保留“未知异常兜底 + 人工复核 + 持续学习”，不能承诺一次训练永久稳定。

### 2.5 A survey of deep learning for industrial visual anomaly detection

- 年份：2025
- 期刊：Artificial Intelligence Review
- DOI：10.1007/s10462-025-11287-7
- 链接：https://link.springer.com/article/10.1007/s10462-025-11287-7

核心观点：

- 工业异常检测和普通异常检测不同，存在细微外观变化、缺陷样本稀缺、实时性和准确性强约束。
- 现实挑战包括缺陷样本少、标注困难、结构异常和语义异常并存、工业环境变化。

与我们方案的关系：

- 支撑 normal-first、无监督/半监督、少样本路线的必要性。
- 支撑将结构异常和语义异常分开处理。

### 2.6 Active learning for industrial defect detection: a study on hybrid sampling strategies

- 年份：2026 在线 / 2025 接收
- 期刊：The International Journal of Advanced Manufacturing Technology
- DOI：10.1007/s00170-025-17378-7
- 链接：https://link.springer.com/article/10.1007/s00170-025-17378-7

核心观点：

- 工业缺陷检测中标注成本高，主动学习用采样策略挑选最值得标注的样本。
- 混合采样可以兼顾不确定性和多样性。

与我们方案的关系：

- 支撑“人工只看 uncertain 和高价值样本”的闭环复核策略。
- 支撑把人工复核资源集中到最有信息量的候选区域。

## 3. 目前行业和论文常见处理方式

### 3.1 监督检测：YOLO/Mask R-CNN/SegFormer

适用条件：

- 缺陷类别明确。
- 有足够 NG 标注。
- 工况稳定。
- 客户更关心已知缺陷检测。

常见做法：

- 收集 NG。
- 标 box/mask。
- 训练 YOLO/YOLO-seg/Mask R-CNN。
- 针对小目标改 neck/head/attention/loss。

真实问题：

- 前期 NG 样本不足。
- 新缺陷出现后模型不认识。
- 论文容易变成“又改了一个 YOLO 模块”。

### 3.2 无监督异常检测：PatchCore/EfficientAD/FastFlow/PaDiM

适用条件：

- OK 样本多，NG 样本少。
- 缺陷类型未知或偶发。
- 客户能接受异常热力图和阈值复核。

常见做法：

- 只用 OK 训练。
- 输出 anomaly score 和 heatmap。
- 人工调阈值。
- 高分样本复检。

真实问题：

- 容易误报正常变化。
- 不天然输出缺陷类别。
- 阈值跨批次不稳定。
- heatmap 不能直接当标签。

### 3.3 合成缺陷/自监督

适用条件：

- 真实 NG 少，但缺陷形态可模拟。
- 表面类缺陷比较多。

常见做法：

- CutPaste、NSA、DRAEM、扩散模型、GAN 合成异常。
- 用合成异常训练分割/分类。

真实问题：

- 合成缺陷和真实缺陷存在 domain gap。
- 对工艺相关缺陷、弱对比缺陷、语义异常不一定有效。

### 3.4 弱监督/半监督/伪标签

适用条件：

- 有未标注数据。
- 有少量标注或人工复核能力。
- 希望降低标注成本。

常见做法：

- 先用无监督/弱监督模型找候选。
- 生成伪标签。
- 过滤高置信样本。
- 再训练监督模型。

真实问题：

- 伪标签噪声会污染后续模型。
- 需要质量门控和人工抽检。

### 3.5 主动学习 + 人机闭环

适用条件：

- 客户有质检专家。
- 标注资源有限。
- 项目要长期迭代。

常见做法：

- 模型挑不确定样本。
- 人工复核。
- 更新数据集。
- 定期重训。

真实问题：

- 很多论文只做离线实验，缺少产线闭环。
- 人工复核系统和数据版本管理反而是落地关键。

### 3.6 先做机器视觉和光学，再上深度学习

真实工业里非常常见：

- 固定治具。
- 改光源。
- 改相机和镜头。
- 加背光、同轴光、暗场、偏振、多角度。
- 做 ROI 定位、平场校正、背景扣除。
- 再上异常检测或 YOLO。

这条路线论文里经常被弱化，但工程里最关键。

## 4. 我们方案的真实研究空白

### 空白 1：完整闭环少

很多工作只做一个点：

- 改异常检测模型。
- 改 YOLO。
- 改伪标签生成。
- 改主动学习采样。

但把它们落成“客户可执行的工业数据闭环”的论文和产品并不多。

### 空白 2：异常热图到可训练标签的质量控制

这是最关键的技术空白：

- 什么阈值生成候选？
- 如何过滤正常边缘、反光、纹理变化？
- 如何衡量伪标签可靠性？
- 何时进入人工复核？
- 如何避免训练集污染？

### 空白 3：已知缺陷和未知异常的融合

YOLO 擅长已知缺陷，PatchCore 擅长未知异常发现。两者融合目前没有统一工业标准：

- 冲突时听谁的？
- 阈值怎么定？
- unknown NG 怎么流转？
- 新缺陷什么时候变成已知类别？

### 空白 4：真实工况漂移

公开数据集通常低估了真实场景的难度。MVTec AD 2 和 ISP-AD 都在强调这个问题。真实客户现场需要处理：

- 光照变化。
- 批次变化。
- 工装变化。
- 相机偏移。
- 产品正常差异变大。
- 新缺陷出现。

### 空白 5：工业验收指标与论文指标脱节

论文常看 AUROC、AU-PRO、mAP；客户更关心：

- 漏检率。
- 误杀率。
- 每天复核量。
- 节拍。
- 返工成本。
- 模型维护成本。

这也是我们方案可以切入的地方。

## 5. 方案定位建议

不要说：

> 我们做了一个 PatchCore + YOLO 拼接模型。

建议说：

> 我们做的是一套 normal-first 工业缺陷检测闭环：在缺陷样本稀缺时先用 OK 样本建立正常模型，通过异常热图挖掘候选缺陷，再用人工或小模型做质量门控，把确认样本沉淀为 YOLO/YOLO-seg 的监督训练数据，同时保留未知异常兜底能力。

这个定位更接近真实工业问题，也比单纯模型改进更有商业和研究空间。

