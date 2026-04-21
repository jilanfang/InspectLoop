import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class ManifestTests(unittest.TestCase):
    def test_manifest_validation_requires_customer_fields(self):
        from nfdi.datasets.manifest import load_manifest

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.csv"
            path.write_text(
                "image_id,path,label_status,product,line,station,batch,capture_time,source,review_status\n"
                "img-1,ok/a.png,ok,widget,line_01,station_01,batch_1,2026-04-21T00:00:00Z,camera,unreviewed\n",
                encoding="utf-8",
            )

            records = load_manifest(path)

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["label_status"], "ok")
        self.assertEqual(records[0]["product"], "widget")

    def test_manifest_validation_rejects_missing_required_field(self):
        from nfdi.datasets.manifest import ManifestError, load_manifest

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metadata.csv"
            path.write_text("image_id,path,label_status\nimg-1,ok/a.png,ok\n", encoding="utf-8")

            with self.assertRaises(ManifestError):
                load_manifest(path)


class PreprocessingTests(unittest.TestCase):
    def test_image_quality_stats_flags_overexposure(self):
        from nfdi.preprocessing.quality import assess_image_array

        image = [[255 for _ in range(8)] for _ in range(8)]
        result = assess_image_array(image, overexposed_mean=245)

        self.assertFalse(result["ok"])
        self.assertIn("overexposed", result["issues"])
        self.assertEqual(result["mean"], 255.0)


class RoiTests(unittest.TestCase):
    def test_heatmap_connected_components_become_roi_candidates(self):
        from nfdi.roi.heatmap import heatmap_to_rois

        heatmap = [
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.8, 0.9, 0.0],
            [0.0, 0.7, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.6],
        ]

        rois = heatmap_to_rois(heatmap, threshold=0.5, min_area=2)

        self.assertEqual(len(rois), 1)
        self.assertEqual(rois[0]["bbox_xyxy"], [1, 1, 2, 2])
        self.assertAlmostEqual(rois[0]["score"], 0.9)
        self.assertEqual(rois[0]["area"], 3)


class RankingTests(unittest.TestCase):
    def test_candidates_are_ranked_by_review_risk(self):
        from nfdi.ranking.score import rank_candidates

        candidates = [
            {"roi_id": "a", "anomaly_score": 0.4, "yolo_confidence": 0.1, "novelty_score": 0.0, "known_fp_similarity": 0.0},
            {"roi_id": "b", "anomaly_score": 0.5, "yolo_confidence": 0.4, "novelty_score": 0.2, "known_fp_similarity": 0.0},
            {"roi_id": "c", "anomaly_score": 0.8, "yolo_confidence": 0.4, "novelty_score": 0.2, "known_fp_similarity": 0.9},
        ]

        ranked = rank_candidates(candidates)

        self.assertEqual([item["roi_id"] for item in ranked], ["b", "a", "c"])
        self.assertGreater(ranked[0]["risk_score"], ranked[1]["risk_score"])


class MetricsTests(unittest.TestCase):
    def test_review_metrics_measure_top_k_recall_and_ng_yield(self):
        from nfdi.metrics.review import review_acceleration_metrics

        candidates = [
            {"roi_id": "r1", "image_id": "i1", "rank": 1},
            {"roi_id": "r2", "image_id": "i2", "rank": 2},
            {"roi_id": "r3", "image_id": "i3", "rank": 3},
        ]
        ground_truth = [
            {"gt_id": "g1", "image_id": "i1", "matched_roi_id": "r1"},
            {"gt_id": "g2", "image_id": "i3", "matched_roi_id": "r3"},
        ]

        metrics = review_acceleration_metrics(candidates, ground_truth, top_k=2, reviewed_count=3, review_minutes=1.5)

        self.assertEqual(metrics["true_ng_recall_at_top_k"], 0.5)
        self.assertEqual(metrics["ng_found_per_100_reviewed_roi"], 100.0 / 3.0)
        self.assertEqual(metrics["human_time_per_image_seconds"], 30.0)


class ReviewQueueTests(unittest.TestCase):
    def test_review_queue_writes_jsonl_in_rank_order(self):
        from nfdi.review.queue import write_review_queue

        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "queue.jsonl"
            write_review_queue(
                [
                    {"roi_id": "b", "risk_score": 2.0},
                    {"roi_id": "a", "risk_score": 3.0},
                ],
                output,
            )
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]

        self.assertEqual([row["roi_id"] for row in rows], ["a", "b"])
        self.assertEqual(rows[0]["review_status"], "pending")


if __name__ == "__main__":
    unittest.main()
