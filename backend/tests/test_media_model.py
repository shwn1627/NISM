import unittest
from unittest.mock import patch

from modules.media_model import analyze_media


class MediaModelTests(unittest.TestCase):
    def test_existing_half_threshold_and_status_bands(self):
        frame = object()
        with patch("modules.media_model._load", return_value=(None, None, "cpu", 0)), patch(
            "modules.media_model._score_frame", return_value=0.5
        ):
            result = analyze_media([(0.0, frame)])

        self.assertEqual(result["status"], "inconclusive")
        self.assertEqual(result["risk"], 50)
        self.assertIn("1 of 1 frame(s) scored >= 0.50", result["indicators"][1])
        self.assertEqual(result["module"], "media")

    def test_high_mean_score_uses_existing_manipulation_status(self):
        with patch("modules.media_model._load", return_value=(None, None, "cpu", 0)), patch(
            "modules.media_model._score_frame", return_value=0.7
        ):
            result = analyze_media([(0.0, object())])
        self.assertEqual(result["status"], "potentially_manipulated")


if __name__ == "__main__":
    unittest.main()
