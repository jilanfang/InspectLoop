# 技术架构

## 1. 模块总览

```text
数据采集层
  ↓
数据治理层
  ↓
正常建模层
  ↓
候选生成层
  ↓
复核与小模型层
  ↓
监督学习层
  ↓
线上推理层
  ↓
反馈闭环层
```

## 2. 数据采集层

目标是保证输入稳定，而不是把所有问题交给模型。

最小要求：

- 固定相机、镜头、光源、曝光、距离。
- 固定产品姿态或可定位 ROI。
- 每张图保留工位、产品型号、批次、拍摄参数。
- 每个产品/工位建立独立数据目录。

推荐目录结构：

```text
dataset/
  customer_a/
    line_01/
      product_x/
        ok/
        ng_unlabeled/
        review/
        metadata.csv
```

## 3. 数据治理层

数据治理比模型更重要。

必须做：

- 去重：避免同一张或高度相似图重复进入 OK 库。
- 清洗：剔除明显错误拍摄、遮挡、过曝、空图。
- 分层：按产品、工位、光源、批次拆分。
- 划分：OK 样本拆成 train/val/test。
- 留档：每次训练记录数据版本。

建议保留字段：

- `image_id`
- `customer`
- `line`
- `station`
- `product_type`
- `batch`
- `capture_time`
- `label_status`: `ok`, `ng`, `uncertain`, `unknown`
- `reviewer`
- `review_result`
- `model_version`

## 4. 正常建模层

### 4.1 PatchCore

适合作为第一 POC 模型。

优点：

- 只需要 OK 样本。
- 训练快。
- 输出异常热力图，便于解释。
- 适合冷启动。

限制：

- 对对齐、背景、批次变化敏感。
- 高分辨率图像需要切图。
- 实时性和内存需要工程优化。

### 4.2 EfficientAD

适合作为第二模型或在线模型候选。

优点：

- 延迟低。
- 学生-教师结构适合工业异常检测。
- 可作为 PatchCore 的速度补充。

限制：

- 对训练数据稳定性要求高。
- 解释性通常不如 PatchCore 直观。

### 4.3 其他备选

- PaDiM：简单基线。
- FastFlow / CFlow：概率建模路线。
- DRAEM / DSR：合成异常训练，适合表面缺陷，但合成缺陷和真实缺陷可能有差距。
- WinCLIP / AnomalyCLIP：可用于冷启动探索，不建议直接作为最终工业模型。

## 5. 候选生成层

PatchCore/EfficientAD 输出的是 anomaly map，不是干净标签。必须经过后处理。

推荐流程：

1. 对 anomaly map 做归一化。
2. 使用低阈值优先保证召回。
3. 形态学开闭运算去噪。
4. 连通域分析生成候选区域。
5. 过滤过小、过大、靠近无效区域的候选。
6. 生成 ROI crop、box、mask。
7. 记录候选区域特征。

候选区域特征：

- anomaly score 最大值、均值、面积积分。
- ROI 面积。
- 长宽比。
- 位置。
- 与边缘/夹具距离。
- 来源模型版本。

重要规则：

> anomaly map 不能直接等于 YOLO 标签。它只能生成候选，必须经过人工、小模型或规则过滤。

## 6. 复核与小模型层

### 6.1 是否需要小模型

结论：

- POC 阶段：可以不要。
- 闭环阶段：建议需要。
- 大规模线上阶段：基本需要。

原因：

- PatchCore 类模型通常宁可多报，不能漏报。
- 高召回会带来大量假阳性。
- 假阳性如果直接进入 YOLO 训练集，会污染监督模型。
- 小模型可以作为低成本过滤器，不承担最终裁决。

### 6.2 小模型输入

不要只输入 ROI 图片，建议输入多模态特征：

- ROI crop。
- ROI 在原图中的位置。
- anomaly score。
- ROI 面积、长宽比。
- 产品型号、工位、光源。
- 是否靠近边缘/固定高反光区域。

### 6.3 小模型输出

推荐三分类：

- `OK`: 明显误报。
- `NG`: 高置信缺陷。
- `uncertain`: 需要人工复核。

不要做纯二分类，因为工业现场最有价值的是把不确定样本交给人，而不是强行自动判断。

### 6.4 小模型选择

阶段 1：不用小模型。

阶段 2：特征 + 轻量分类器。

- DINOv2/ResNet/EfficientNet 提特征。
- Logistic Regression、SVM、LightGBM 做分类。
- 优点是少量样本也能工作，训练快，可解释性更强。

阶段 3：轻量 CNN。

- MobileNetV3-Small。
- EfficientNet-B0。
- ResNet18。
- YOLO-cls-n/s。

选择建议：

- ROI 样本少于 500：先不用深度小模型，人工复核或传统分类器。
- ROI 样本 500-3000：特征提取 + SVM/LightGBM。
- ROI 样本大于 3000 且类别稳定：MobileNetV3/EfficientNet-B0。

## 7. 监督学习层

YOLO/YOLO-seg 只训练已验证缺陷，不承担未知异常发现。

训练数据来源：

- 人工确认的 NG ROI。
- 高置信小模型筛选且抽检通过的 NG ROI。
- 客户历史已标注 NG。
- 现场复检确认 NG。

模型选择：

- 缺陷边界不重要：YOLO detect。
- 缺陷形态、面积、长度重要：YOLO-seg。
- 斜向长条缺陷：可评估 OBB，但划痕类仍优先 seg。
- 微小缺陷：切图训练和切图推理。

标签原则：

- 类别要少而清晰。
- 不确定类别先归为 `unknown_defect`。
- 先保证 OK/NG 判定，再细分缺陷类型。
- 所有训练标签必须有来源记录。

## 8. 线上推理层

推荐并行或串行融合：

### 8.1 并行策略

```text
输入图像
  ├─ YOLO/YOLO-seg → 已知缺陷结果
  └─ PatchCore/EfficientAD → 未知异常结果
```

优点：

- 稳定。
- 可解释。
- 不会因为 YOLO 漏掉未知缺陷而放行。

### 8.2 串行策略

```text
输入图像
  ↓
PatchCore/EfficientAD 初筛
  ↓
疑似区域进入 YOLO/小模型
```

优点：

- 节省算力。
- 适合大图或高节拍场景。

缺点：

- 如果异常检测漏掉，后续模型没有机会补救。

默认建议：

- POC 和高风险场景用并行。
- 节拍压力大时再做串行优化。

## 9. 反馈闭环层

每个线上样本都进入以下状态之一：

- `auto_ok`
- `auto_ng_known`
- `auto_ng_unknown`
- `uncertain_manual_review`
- `false_positive`
- `false_negative`
- `new_defect_type`

每周或每批次做一次：

- 新 NG 样本入库。
- false positive 归因。
- false negative 复盘。
- 阈值校准。
- YOLO 数据集更新。
- 正常库更新。
- 数据漂移分析。

## 10. 工程验收指标

不要只看 mAP 或 AUROC。

必须看：

- 漏检率。
- 误杀率。
- 每张图平均处理时间。
- 每天人工复核量。
- 新缺陷发现率。
- 训练数据污染率。
- 不同批次稳定性。
- 模型版本回滚能力。

