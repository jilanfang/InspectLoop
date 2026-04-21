# 人工加速型工业缺陷检测策略

## 1. 重新定义问题

当前客户真实情况：

- OK 样本通常比较容易获得。
- NG 有效样本很少，可能只有 20-30 张。
- 缺陷可以由人工检出，但人工全图查找慢、累、容易疲劳。
- 引入机器的第一目标不是完全替代人工，而是加速人工检出速度。

因此，问题不应定义为：

> 训练一个模型自动判断 OK/NG。

更合理的定义是：

> 训练一个高召回候选发现系统，把人工从“全图搜索”变成“候选区域复核”，并在复核过程中逐步积累可监督训练数据。

## 2. 核心指标要改变

传统模型指标：

- mAP。
- precision。
- recall。
- AUROC。

在这个阶段不够。真正要看：

- 人工平均每张图复核时间下降多少。
- 每 100 个候选 ROI 能发现多少真实 NG。
- 真 NG 是否能进入候选列表。
- 人工是否信任候选热区。
- 候选数量是否可控。
- 漏掉高风险 NG 的概率。
- 每一轮复核后模型是否变得更省人工。

推荐核心指标：

```text
human_time_per_image
true_ng_recall_at_review_budget
roi_hit_rate
ng_found_per_100_reviewed_roi
false_positive_cluster_count
uncertain_queue_size
label_pollution_rate
```

## 3. 总体方案

```text
OK 样本库
  ↓
正常建模 / PatchCore / EfficientAD
  ↓
异常热区和 ROI 候选
  ↓
少量 NG + 大量 OK hard negative
  ↓
YOLO/YOLO-seg 或弱监督定位模型
  ↓
候选融合和风险排序
  ↓
人工只复核 Top-K ROI
  ↓
复核结果进入案例库和训练集
  ↓
下一轮模型更会找、更少误报
```

## 4. 比单纯 PatchCore 更优的方向

### 4.1 ROI-level 人工加速，而不是 image-level 自动判定

PatchCore 常见做法是给整张图一个异常分数。但人工真正需要的是：

- 看哪里。
- 为什么看这里。
- 这个位置历史上像什么。
- 是否值得优先复核。

因此系统应输出 ROI 队列：

```text
ROI 1: 高异常 + YOLO 疑似 + 历史不相似
ROI 2: 中异常 + 与历史 NG 相似
ROI 3: 高异常 + 靠近固定反光区，可能误报
```

突破点：

> 从 image-level anomaly detection 转向 ROI-level risk ranking。

### 4.2 YOLO 不做最终裁判，先做候选放大器

NG 只有 20-30 张时，直接训练 YOLO 做最终检测风险很大。更合理的用途是：

- 低阈值检出疑似区域。
- 和 PatchCore 候选互相补充。
- 把明显已知缺陷排到前面。
- 不直接决定 OK。

初期 YOLO 的定位：

```text
YOLO = known-defect candidate proposer
PatchCore/EfficientAD = unknown-anomaly candidate proposer
Human = final reviewer
```

突破点：

> YOLO-first detection 改成 YOLO-assisted review。

### 4.3 少量 NG + 大量 OK hard negative

20-30 张 NG 不够训练完整检测器，但足够做两件事：

1. 建立已知缺陷的粗特征。
2. 收集 false positive hard negative。

训练策略：

- 用 20-30 张 NG 标出缺陷 ROI。
- 从 OK 图里挖大量容易误报的 hard negative。
- 训练一个高召回、低阈值的 YOLO/YOLO-seg。
- 模型输出不直接判 NG，而是进入人工复核。

关键不是追求 precision，而是控制：

- 候选数量。
- 真 NG 排名。
- 人工复核效率。

### 4.4 弱监督定位：只有整图 NG 也能开始

很多客户可能有 NG 图，但没有框或 mask。可以研究：

- image-level NG label。
- attention/CAM 定位。
- anomaly map 辅助定位。
- SAM/分割模型辅助候选 mask。
- 人工只确认候选，而不是从零画框。

突破点：

> 从 full annotation 转为 weak annotation to reviewable ROI。

这比要求客户一开始精标缺陷更现实。

### 4.5 合成缺陷不是为了造真数据，而是为了训练“注意力”

近期有 YOLO + Stable Diffusion 的 few-shot defect detection 工作，思路是用扩散模型扩充少样本缺陷。但工业里不能盲信合成缺陷。

更稳妥的定位：

- 合成缺陷不直接当真实 NG。
- 用来训练模型注意划痕、斑点、裂纹、破损等形态。
- 真实客户 NG 仍作为校准边界。
- 合成样本只进入候选模型，不直接进入最终验收模型。

突破点：

> synthetic defects for recall pretraining, real defects for calibration。

### 4.6 案例记忆库比大模型更早产生价值

人工加速最需要的是相似案例：

```text
当前 ROI
  ↓
向量检索
  ↓
历史最相似 OK / NG / false positive
  ↓
人工快速判断
```

价值：

- 新人复核更快。
- 缺陷标准更一致。
- false positive 能聚类。
- 新缺陷能自动成簇。

突破点：

> inspection memory before full automation。

### 4.7 风险感知主动学习

不是随机挑图给人工看，而是挑最值得看的 ROI。

优先级：

- PatchCore 高异常。
- YOLO 没检出但异常高。
- 和历史案例不相似。
- 来自新批次/新工位。
- 小模型不确定。
- 位于高风险产品区域。

突破点：

> ROI-level risk-aware active learning。

## 5. 推荐技术路线

### Stage A：无大模型人工加速基线

输入：

- OK 图 300-1000 张。
- NG 图 20-30 张。
- 少量人工框或点标注。

模型：

- PatchCore/EfficientAD。
- YOLO/YOLO-seg 低阈值候选。

输出：

- ROI 候选队列。
- anomaly heatmap。
- known defect candidate。
- 人工复核结果。

目标：

- 把人工看全图变成看 Top-K 候选。

### Stage B：候选融合和排序

融合分数：

- anomaly score。
- YOLO confidence。
- ROI 面积。
- ROI 位置。
- 历史相似度。
- 是否来自 known false positive 区域。
- 是否来自新批次。

输出：

```text
risk_score = anomaly + yolo + novelty + location_risk - known_fp_similarity
```

目标：

- 让真 NG 尽量排在前面。
- 控制人工复核队列长度。

### Stage C：hard negative 驱动的 YOLO 迭代

流程：

```text
YOLO 低阈值报一堆候选
  ↓
人工标出 false positive
  ↓
false positive 作为 hard negative
  ↓
重新训练/校准 YOLO
```

目标：

- 不是一开始提高最终精度。
- 而是持续减少无意义候选。

### Stage D：向量案例记忆库

每个 ROI 入库：

- 图像 crop。
- embedding。
- anomaly score。
- YOLO score。
- 复核结论。
- 缺陷类别。
- false positive 原因。
- 工位/批次/时间。

目标：

- 人工复核时自动显示相似案例。
- 辅助新缺陷聚类。
- 辅助主动学习。

### Stage E：小模型分流

有足够 ROI 后训练：

- OK。
- NG。
- uncertain。

模型：

- DINOv2/ResNet/EfficientNet embedding + SVM/LightGBM。
- MobileNetV3/EfficientNet-B0/ResNet18。

目标：

- 拦截明显 false positive。
- 保留高风险 uncertain 给人工。

## 6. 在 YOLO 基础上的优化方向

### 6.1 从最终检测器变成候选器

YOLO 不直接输出最终 OK/NG，而输出可复核 ROI。

研究问题：

- YOLO 低阈值下如何排序候选？
- 如何控制候选数量？
- 如何与 PatchCore heatmap 融合？

### 6.2 从 box 变成 seg

很多工业缺陷边界不规则。YOLO-seg 比 YOLO detect 更适合：

- 划痕。
- 裂纹。
- 污渍。
- 斑点。
- 破损。

研究问题：

- 20-30 张 NG 时，box、point、mask 哪种标注性价比最高？
- SAM 辅助 mask 后人工修正是否比画框更快？

### 6.3 高分辨率切图

工业缺陷常常很小。直接缩图会丢缺陷。

策略：

- 先 ROI 定位。
- 重叠切图。
- tile-level YOLO。
- 结果映射回原图。

研究问题：

- tile 大小和重叠率如何影响人工复核效率？
- 哪种切图策略能用最少候选覆盖最多 NG？

### 6.4 hard negative mining

客户 OK 图很多，里面最有价值的是容易被误报的 OK。

策略：

- 用 PatchCore/YOLO 找 OK 中的高风险误报。
- 人工确认是 OK。
- 作为 hard negative 训练或校准。

研究问题：

- hard negative 数量和类型如何影响候选质量？
- 是否能显著减少人工无效复核？

### 6.5 伪标签质量门控

PatchCore/YOLO/SAM 生成候选后，不能直接当标签。

门控：

- 多模型一致性。
- 相似案例。
- 小模型分流。
- 人工抽检。

研究问题：

- 哪些伪标签可以安全进入 YOLO 训练？
- 哪些只能作为 review candidate？

## 7. 业界空白方向

### 空白 1：人工加速指标体系

大多数论文追 mAP/AUROC，但客户第一阶段要的是：

- 人工速度提升。
- 人工疲劳降低。
- NG 更容易被找到。
- 每天复核量可控。

可以提出：

> Human-Accelerated Inspection Metrics。

### 空白 2：ROI 级主动学习

现有主动学习很多是 image-level。工业现场更适合 ROI-level。

可以提出：

> ROI-level risk-aware active learning for defect inspection。

### 空白 3：候选发现系统，而不是自动判定系统

真实早期项目不应该承诺全自动。

可以提出：

> Review-first defect detection framework。

### 空白 4：缺陷案例记忆库

很多系统训练完模型就结束，没有把人工经验沉淀为可检索资产。

可以提出：

> Defect case memory for industrial visual inspection。

### 空白 5：known/unknown 双通道与人工队列

YOLO 检 known defect，PatchCore 检 unknown anomaly，人工看冲突和未知。

可以提出：

> Known-defect detector + unknown-anomaly sentinel + human review queue。

## 8. 推荐的突破主线

最值得做的不是“YOLO 模型调优”，而是：

> 面向缺陷样本极少场景的人机协同工业视觉检出加速框架。

英文可以表达为：

> Human-Accelerated Normal-First Defect Inspection with YOLO-assisted Candidate Discovery and ROI-level Active Review。

核心贡献：

1. 重新定义目标：从自动判定变成人工检出加速。
2. 用 PatchCore/EfficientAD 发现 unknown anomaly。
3. 用 YOLO/YOLO-seg 在 20-30 张 NG 下做 known defect candidate proposer。
4. 用 ROI-level risk ranking 控制人工复核队列。
5. 用 hard negative mining 持续减少无效候选。
6. 用向量案例记忆库沉淀人工经验。
7. 用人工时间、ROI 命中率、每 100 ROI 发现 NG 数量作为核心指标。

