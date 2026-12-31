import unittest

from risk import aggregate


class RiskAggregationTests(unittest.TestCase):
    def test_media_never_changes_overall_risk_or_escalation(self):
        fraud_modules = {
            "identity": {"status": "unverified", "risk": 35, "indicators": []},
            "investment": {"status": "suspicious", "risk": 50, "indicators": []},
            "platform": {"status": "not_verified", "risk": 30, "indicators": []},
        }
        without_media = aggregate(fraud_modules)

        for media_risk in (0, 50, 100):
            with self.subTest(media_risk=media_risk):
                with_media = aggregate({
                    **fraud_modules,
                    "media": {
                        "status": "indicators_observed",
                        "risk": media_risk,
                        "indicators": ["Experimental model output"],
                    },
                })
                self.assertEqual(with_media, without_media)

    def test_media_is_not_reported_as_a_missing_fraud_risk_check(self):
        result = aggregate({
            "media": {"status": "unavailable", "risk": None, "indicators": []},
            "investment": {"status": "suspicious", "risk": 50, "indicators": []},
        })

        self.assertEqual(result["weights"]["media"], 0.0)
        self.assertIn("media", result["excluded_modules"])
        self.assertNotIn(
            "media",
            [check["module"] for check in result["missing_checks"]],
        )


if __name__ == "__main__":
    unittest.main()
