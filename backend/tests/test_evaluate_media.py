import csv
import tempfile
import unittest
from pathlib import Path

from evaluation.scripts.evaluate_media import compute_metrics, load_manifest


class MediaEvaluationMetricTests(unittest.TestCase):
    def create_manifest(self, directory):
        manifest_path = Path(directory) / "manifest.csv"
        columns = (
            "sample_id", "path", "label", "group_id", "condition", "split", "source", "source_license",
        )
        rows = []
        for label in ("real", "fake"):
            for index in range(20):
                group_id = f"{label}-{index:02}"
                for condition in ("original", "jpeg_q70"):
                    sample_id = f"{group_id}-{condition}"
                    media_path = Path(directory) / f"{sample_id}.jpg"
                    media_path.write_bytes(f"{sample_id}-contents".encode())
                    rows.append({
                        "sample_id": sample_id,
                        "path": media_path.name,
                        "label": label,
                        "group_id": group_id,
                        "condition": condition,
                        "split": "test",
                        "source": "synthetic unit-test fixture",
                        "source_license": "test-only; not a media dataset",
                    })
        with manifest_path.open("w", newline="", encoding="utf-8") as manifest_file:
            writer = csv.DictWriter(manifest_file, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        return manifest_path, rows

    def test_confusion_matrix_metrics_and_inference_time(self):
        predictions = [
            {"label": "fake", "predicted": "fake",
                "inference_ms": 10.0, "error": ""},
            {"label": "fake", "predicted": "real",
                "inference_ms": 20.0, "error": ""},
            {"label": "real", "predicted": "fake",
                "inference_ms": 30.0, "error": ""},
            {"label": "real", "predicted": "real",
                "inference_ms": 40.0, "error": ""},
            {"label": "fake", "predicted": "",
                "inference_ms": 50.0, "error": "decode error"},
        ]
        result = compute_metrics(predictions)
        self.assertEqual(result["confusion_matrix"], {
                         "tp": 1, "fp": 1, "fn": 1, "tn": 1})
        self.assertEqual(result["samples"], 5)
        self.assertEqual(result["scored"], 4)
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["accuracy"], 0.5)
        self.assertEqual(result["average_inference_ms"], 25.0)

    def test_all_failed_files_are_counted_without_inventing_metrics(self):
        result = compute_metrics([
            {"label": "fake", "predicted": "",
                "inference_ms": 5.0, "error": "decode error"},
        ])
        self.assertEqual(result["errors"], 1)
        self.assertEqual(result["scored"], 0)
        self.assertIsNone(result["average_inference_ms"])

    def test_manifest_requires_distinct_originals_and_paired_compressions(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest_path, rows = self.create_manifest(directory)
            self.assertEqual(len(load_manifest(manifest_path)), 80)

            first = Path(directory) / rows[0]["path"]
            second = Path(directory) / rows[2]["path"]
            second.write_bytes(first.read_bytes())
            with self.assertRaisesRegex(ValueError, "identical file contents"):
                load_manifest(manifest_path)


if __name__ == "__main__":
    unittest.main()
