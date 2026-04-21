# Normal-First Defect Inspection

客户 POC + 研究可复现的工业缺陷检测脚手架。

第一版目标不是全自动 OK/NG，而是把人工从全图查找变成候选 ROI 复核：

```text
OK 样本建模
  -> PatchCore/EfficientAD 异常候选
  -> 少量 NG 训练 YOLO 候选器
  -> ROI 融合排序
  -> 人工复核 Top-K
  -> hard negative / 真 NG 回流
```

## Quick Start

核心测试不依赖第三方包：

```bash
python3 -m unittest discover -s tests
```

安装本地包：

```bash
python3 -m pip install -e .
```

按需安装可选能力：

```bash
python3 -m pip install -e '.[anomaly,yolo,vision,analysis,deploy]'
```

训练和导出脚本默认是 dry-run/命令生成模式。安装对应可选依赖后，追加 `--execute` 可以直接调用 Anomalib 或 Ultralytics。

## Core Workflows

校验客户 manifest：

```bash
python3 scripts/prepare_dataset.py --manifest data/raw/customer_x/line_01/station_01/product_a/metadata.csv --output data/manifests/customer_x_splits.json
```

从 anomaly heatmap 生成候选 ROI：

```bash
python3 scripts/generate_roi_candidates.py --input outputs/runs/anomaly/predictions.json --output data/interim/roi_candidates.jsonl --threshold 0.5
```

候选排序并生成复核队列：

```bash
python3 scripts/score_candidates.py --input data/interim/roi_candidates.jsonl --output data/interim/scored_candidates.jsonl
python3 scripts/build_review_queue.py --input data/interim/scored_candidates.jsonl --output outputs/review_queues/queue.jsonl
```

评估人工加速指标：

```bash
python3 scripts/evaluate_experiment.py --candidates outputs/review_queues/queue.jsonl --ground-truth data/manifests/gt_matches.jsonl --output outputs/reports/metrics.json --top-k 20
```

生成静态复核页面：

```bash
python3 scripts/render_review_html.py --input outputs/review_queues/queue.jsonl --output outputs/reports/queue.html
```

## Experiment Matrix

- `configs/experiments/baseline_yolo_fewshot.yaml`
- `configs/experiments/baseline_patchcore.yaml`
- `configs/experiments/patchcore_yolo_pseudolabel.yaml`
- `configs/experiments/human_accelerated_roi_review.yaml`

## Data Layout

```text
data/raw/customer_x/
  line_01/
    station_01/
      product_a/
        ok/
        ng/
        unknown/
        metadata.csv
```

`metadata.csv` must contain:

```text
image_id,path,label_status,product,line,station,batch,capture_time,source,review_status
```

## Important Licensing Note

Public industrial datasets such as MVTec AD are typically research/non-commercial datasets. Use them for reproducible experiments and method comparison, not for commercial customer model training unless the license explicitly allows it.
