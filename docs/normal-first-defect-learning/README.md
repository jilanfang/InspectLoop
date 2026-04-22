# Normal-First Defect Learning

一套面向真实工业场景的通用缺陷检测闭环方案。

核心假设：

> 很多客户在项目初期没有足够的缺陷样本，甚至不知道未来会出现哪些 NG 类型。与其一开始要求客户提供几百张缺陷图，不如先学习合格品的正常分布，再从异常样本里逐步沉淀可监督训练数据。

## 文件说明

- `solution-plan.md`：完整可落地方案，适合给客户、合作方、内部团队讲清楚整体路线。
- `technical-architecture.md`：技术架构、模块边界、模型选择、小模型是否需要。
- `pilot-playbook.md`：跨行业客户试点验证流程、数据要求、验收指标、报价前信息清单。
- `research-notes.md`：论文依据、主流路线、研究空白和可包装的创新点。
- `literature-scan-2026.md`：近期论文检索，重点覆盖 PatchCore/伪标签/YOLO/主动学习/真实工业数据集。
- `research-roadmap.md`：分阶段研究路线，从无大模型硬基线逐步加入小模型、向量检索和本地大模型。
- `key-paper-review-and-breakthroughs.md`：关键论文细读综述，拆出和我们方案的差异、空白点和非调参突破方向。
- `industrial-implementation-blueprint.md`：工业现场实施蓝图，覆盖治具、相机、镜头、光源、边缘计算、软件服务、PLC/MES、运维和验收。
- `human-accelerated-inspection-strategy.md`：针对 NG 只有 20-30 张、机器目标是加速人工检出的更现实路线，强调 ROI 候选、YOLO 辅助、hard negative、案例记忆和主动复核。
- `local-hardware-and-deployment-plan.md`：本地硬件与客户部署方案，记录 MacBook Air、XPS、E5 台式机、显卡选择和客户侧机器分档，当前只保存不实施。

## 推荐使用方式

1. 先用 `solution-plan.md` 统一团队和客户对方案的理解。
2. 用 `pilot-playbook.md` 跟客户收集样本、工位、节拍、误杀/漏检边界。
3. 用 `technical-architecture.md` 指导 POC 实现和后续工程化。
4. 用 `research-notes.md` 支撑论文、项目申报、技术白皮书或客户技术答辩。
5. 用 `literature-scan-2026.md` 回答“有没有类似论文”和“真实工业一般怎么处理”。
6. 用 `research-roadmap.md` 设计阶段性实验、客户试点路线和大模型引入节奏。
7. 用 `key-paper-review-and-breakthroughs.md` 提炼论文差异、研究空白和可拓展突破点。
8. 用 `industrial-implementation-blueprint.md` 指导真实客户现场的软硬件落地、成像验证、上线和验收。
9. 用 `human-accelerated-inspection-strategy.md` 处理客户 NG 样本极少、需要先提升人工检出效率的场景。
10. 用 `local-hardware-and-deployment-plan.md` 评估本地硬件采购、E5 是否加显卡，以及客户是否需要高性能机器。

## 方案一句话

先用 OK 样本建立正常模型，用 PatchCore/EfficientAD 发现疑似异常，再通过人工或轻量小模型过滤候选区域，逐步形成 YOLO/YOLO-seg 可训练的真实缺陷数据集，最终形成“已知缺陷检测 + 未知异常兜底”的持续学习闭环。
