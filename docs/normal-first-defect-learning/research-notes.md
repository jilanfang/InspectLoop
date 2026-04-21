# 研究依据与空白

## 1. 已有研究支撑

### PatchCore

PatchCore 的核心是用正常样本的 patch 特征建立 memory bank，测试时通过近邻距离计算异常分数和异常热力图。它支撑了“只用 OK 样本冷启动”的基本路线。

参考：

- PatchCore: Towards Total Recall in Industrial Anomaly Detection  
  https://arxiv.org/abs/2106.08265
- Anomalib PatchCore documentation  
  https://anomalib.readthedocs.io/en/latest/markdown/guides/reference/models/image/patchcore.html

### EfficientAD

EfficientAD 采用学生-教师结构，主打低延迟工业异常检测，适合作为量产阶段候选模型。

参考：

- EfficientAD: Accurate Visual Anomaly Detection at Millisecond-Level Latencies  
  https://arxiv.org/abs/2303.14535
- Anomalib EfficientAD documentation  
  https://anomalib.readthedocs.io/en/latest/markdown/guides/reference/models/image/efficient_ad.html

### YOLO/YOLO-seg

YOLO 适合已知缺陷检测，YOLO-seg 适合需要缺陷形态、面积、轮廓的场景。它不适合作为未知缺陷发现的唯一模型。

参考：

- Ultralytics YOLO documentation  
  https://docs.ultralytics.com/
- YOLO segmentation task documentation  
  https://docs.ultralytics.com/tasks/segment/

### 异常检测到缺陷分类

已有工作探索了从 anomaly detection 输出转为 ROI，再做缺陷分类。这支撑“异常发现 + ROI 分类/复核”的中间层设计。

参考：

- From Anomaly Detection to Defect Classification  
  https://www.mdpi.com/1424-8220/24/2/429

### 两阶段缺陷检测

已有工业缺陷检测工作使用候选区域定位 + 二次分类的两阶段框架。这支撑“小模型作为候选区域过滤器”的工程合理性。

参考：

- A Two-Stage Industrial Defect Detection Framework Based on Improved-YOLOv5 and Optimized-Inception-ResnetV2 Models  
  https://www.mdpi.com/2076-3417/12/2/834

## 2. 为什么现有主流模型不够

### YOLO 的限制

- 需要已标注 NG。
- 对未知缺陷无能为力。
- 缺陷类别变了就需要重新收集和训练。
- 对弱缺陷、小缺陷、低对比缺陷依赖成像质量。
- 普通 box 标注不适合很多细长、散斑、纹理类缺陷。

### PatchCore/EfficientAD 的限制

- 能发现异常，但不天然知道缺陷类别。
- 对工位、批次、光照、姿态、背景变化敏感。
- 输出热力图，不是干净监督标签。
- 阈值选择会直接影响误杀和漏检。
- 长期上线需要处理数据漂移。

### 视觉语言模型的限制

- 零样本能力适合探索，不等于工业可靠性。
- 对微小缺陷、弱纹理、低对比异常不稳定。
- 很难满足低漏检工业验收。

## 3. 研究空白

### 3.1 冷启动到监督学习的数据闭环

很多论文只研究单个模型性能，缺少完整闭环：

```text
OK 建模 → 异常发现 → ROI 生成 → 复核 → YOLO 数据生成 → 已知缺陷训练 → 未知异常兜底
```

这个闭环本身是有研究和工程价值的。

### 3.2 anomaly map 到可靠标签的转换

PatchCore/EfficientAD 输出的是异常热力图。如何把热力图稳定变成可训练的 box/mask，同时避免误把反光、边缘、纹理变化、正常批次差异当缺陷，是核心难点。

可研究方向：

- 自适应阈值。
- 连通域和形态先验。
- 位置先验。
- 多模型一致性。
- 人工少样本复核。
- 小模型不确定性判断。

### 3.3 已知缺陷和未知异常融合决策

YOLO 是 closed-set，PatchCore 是 open-set。如何融合两者：

- 分数归一化。
- 冲突决策。
- 漏检优先还是误杀优先。
- 不确定样本转人工。
- 新缺陷类别创建。

目前没有特别统一的工业标准范式。

### 3.4 真实工业数据漂移

真实工业里，模型不是训练完就结束。漂移来自：

- 新批次。
- 新供应商。
- 光源老化。
- 相机偏移。
- 工装磨损。
- 工艺参数变化。
- 操作员差异。

研究上可以包装为持续学习、域适应、漂移监控和主动学习问题。

### 3.5 人机协同复核效率

工业项目不一定要追求全自动。更现实的价值是：

- 让人工只看最可疑样本。
- 让系统持续积累真实 NG。
- 让人工复核结果反哺模型。

这个方向适合做成产品化壁垒。

## 4. 可包装的创新点

如果做论文、项目申报或技术白皮书，可以这样表达：

1. 提出一种 Normal-First Defect Learning 框架，解决工业缺陷样本稀缺下的冷启动问题。
2. 设计 anomaly map 到候选 ROI 的可靠转换方法，降低全图标注成本。
3. 引入 OK/NG/uncertain 三态复核机制，避免伪标签污染监督模型。
4. 构建已知缺陷检测与未知异常兜底的双通道推理架构。
5. 通过跨行业试点验证框架在不同工业场景中的泛化边界。

## 5. 当前建议的研究路线

短期：

- 做 3-5 个行业小样本 POC。
- 记录 OK 样本量、异常召回、ROI 命中率、复核成本。
- 比较 PatchCore、EfficientAD、YOLO-seg 的分工边界。

中期：

- 建立统一 ROI 复核表和数据版本规范。
- 引入小模型过滤器。
- 做主动学习样本选择。
- 做跨批次漂移监控。

长期：

- 建立行业数据包和行业先验。
- 做私有化可部署平台。
- 做客户侧持续学习系统。
- 形成“视觉检测数据闭环”产品，而不是单点模型服务。

