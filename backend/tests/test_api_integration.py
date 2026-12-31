import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import main
from common import module_result
from risk import aggregate


class CombinedAnalysisIntegrationTests(unittest.TestCase):
    def test_combined_report_integrates_modules_risk_and_report_storage(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "reports.db"
            with patch("store.DB_PATH", database_path), patch(
                "modules.media_model._load", return_value=(None, None, "cpu", 0)
            ):
                with TestClient(main.app) as client:
                    response = client.post(
                        "/analyze/combined",
                        data={"text": "SIMULATED. Guaranteed 5% daily returns, risk-free!"},
                    )
                    self.assertEqual(response.status_code, 200, response.text)
                    report = response.json()

                    self.assertEqual(
                        set(report["modules"]),
                        {"media", "identity", "investment", "platform"},
                    )
                    self.assertEqual(report["modules"]["identity"]["status"], "not_run")
                    self.assertIsNone(report["modules"]["identity"]["risk"])
                    self.assertEqual(report["modules"]["investment"]["status"], "suspicious")
                    self.assertEqual(
                        report["media_assessment"],
                        report["modules"]["media"],
                    )
                    self.assertIsNone(report["media_assessment"]["risk"])
                    self.assertEqual(report["overall"]["weights"]["media"], 0.0)
                    self.assertIn("media", report["overall"]["excluded_modules"])
                    self.assertIn(
                        "identity",
                        [check["module"] for check in report["overall"]["missing_checks"]],
                    )

                    saved = client.get(f"/reports/{report['id']}")
                    self.assertEqual(saved.status_code, 200)
                    self.assertEqual(saved.json()["id"], report["id"])
                    self.assertEqual(saved.json()["modules"], report["modules"])
                    self.assertEqual(
                        saved.json()["media_assessment"],
                        report["media_assessment"],
                    )
                    self.assertEqual(saved.json()["overall"], report["overall"])

    def test_video_media_is_separate_from_combined_fraud_risk_and_saved_report(self):
        video_path = Path(__file__).resolve().parent / "fixtures" / "media" / "test_video.mp4"
        media = module_result(
            "media",
            "indicators_observed",
            ["Experimental model output."],
            risk=100,
            confidence=1.0,
            experimental=True,
            model_id="prithivMLmods/deepfake-detector-model-v1",
            score=0.99,
            assessment="Experimental manipulation indicators observed.",
        )
        ocr_result = {
            "status": "not_run",
            "text": "",
            "normalized_text": "",
            "normalizations_applied": [],
            "lines": [],
            "regions_detected": 0,
            "frames_processed": 0,
            "confidence": None,
            "limitations": [],
            "error": None,
        }
        with tempfile.TemporaryDirectory() as directory:
            database_path = Path(directory) / "reports.db"
            with patch("store.DB_PATH", database_path), patch(
                "modules.media_model._load", return_value=(None, None, "cpu", 0)
            ), patch("main.extract_frames", return_value=[(0.0, object()), (1.5, object())]), patch(
                "main.extract_video_frames", return_value=[]
            ), patch("main.extract_text_from_frames", return_value=ocr_result), patch(
                "main.analyze_media", return_value=media
            ):
                with TestClient(main.app) as client:
                    response = client.post(
                        "/analyze/combined",
                        files={
                            "file": (
                                "test_video.mp4",
                                video_path.read_bytes(),
                                "video/mp4",
                            )
                        },
                        data={
                            "text": "SIMULATED. Guaranteed 5% daily returns, risk-free!",
                            "url": "https://sebi-india-invest.xyz",
                        },
                    )
                    self.assertEqual(response.status_code, 200, response.text)
                    report = response.json()

                    expected_overall = aggregate({
                        key: value
                        for key, value in report["modules"].items()
                        if key != "media"
                    })
                    self.assertEqual(report["overall"], expected_overall)
                    self.assertEqual(report["media_assessment"]["risk"], 100)
                    self.assertNotEqual(
                        report["overall"]["score"],
                        100,
                    )

                    reopened = client.get(f"/reports/{report['id']}")
                    self.assertEqual(reopened.status_code, 200)
                    self.assertEqual(
                        reopened.json()["media_assessment"],
                        report["media_assessment"],
                    )
                    self.assertEqual(reopened.json()["overall"], expected_overall)

    def test_unsupported_format_returns_unavailable_media_assessment(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch("store.DB_PATH", Path(directory) / "reports.db"), patch(
                "modules.media_model._load", return_value=(None, None, "cpu", 0)
            ):
                with TestClient(main.app) as client:
                    response = client.post(
                        "/analyze/combined",
                        files={"file": ("promotion.txt", b"not media", "text/plain")},
                        data={"text": "Investment promotion wording."},
                    )

        self.assertEqual(response.status_code, 200, response.text)
        media = response.json()["media_assessment"]
        self.assertEqual(media["status"], "unavailable")
        self.assertEqual(media["assessment"], "Media analysis unavailable.")
        self.assertIsNone(media["risk"])

    def test_corrupted_video_returns_unavailable_media_assessment(self):
        corrupt_path = Path(__file__).resolve().parent / "fixtures" / "media" / "fake.mp4"
        with tempfile.TemporaryDirectory() as directory:
            with patch("store.DB_PATH", Path(directory) / "reports.db"), patch(
                "modules.media_model._load", return_value=(None, None, "cpu", 0)
            ), patch("main.extract_frames", return_value=[]):
                with TestClient(main.app) as client:
                    response = client.post(
                        "/analyze/combined",
                        files={
                            "file": (
                                "fake.mp4",
                                corrupt_path.read_bytes(),
                                "video/mp4",
                            )
                        },
                        data={"text": "Check this investment promotion."},
                    )

        self.assertEqual(response.status_code, 200, response.text)
        media = response.json()["media_assessment"]
        self.assertEqual(media["status"], "unavailable")
        self.assertIn("No readable media frames", media["error"])
        self.assertEqual(response.json()["modules"]["investment"]["status"], "no_indicators")

    def test_combined_endpoint_rejects_empty_submission(self):
        with patch("modules.media_model._load", return_value=(None, None, "cpu", 0)):
            with TestClient(main.app) as client:
                response = client.post("/analyze/combined")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
