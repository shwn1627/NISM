import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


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
                    self.assertIn(
                        "identity",
                        [check["module"] for check in report["overall"]["missing_checks"]],
                    )

                    saved = client.get(f"/reports/{report['id']}")
                    self.assertEqual(saved.status_code, 200)
                    self.assertEqual(saved.json()["id"], report["id"])
                    self.assertEqual(saved.json()["modules"], report["modules"])

    def test_combined_endpoint_rejects_empty_submission(self):
        with patch("modules.media_model._load", return_value=(None, None, "cpu", 0)):
            with TestClient(main.app) as client:
                response = client.post("/analyze/combined")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
