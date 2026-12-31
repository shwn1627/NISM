import math
import unittest
from unittest.mock import patch

from modules.media_model import MODEL_ID, _load_face_detector, analyze_media


class MediaModelTests(unittest.TestCase):
    def setUp(self):
        self.frames = [(0.0, object()), (1.5, object())]
        self.model_resources = patch(
            "modules.media_model._load",
            return_value=(None, None, "cpu", 0),
        )
        self.face_detector = patch(
            "modules.media_model._load_face_detector",
            return_value=object(),
        )
        self.face_counts = patch(
            "modules.media_model._detect_face_count",
            side_effect=[1, 1],
        )

    def test_video_scores_are_experimental_and_not_a_risk_contribution(self):
        with self.model_resources, self.face_detector, self.face_counts, patch(
            "modules.media_model._score_frame", side_effect=[0.3, 0.5]
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["module"], "media")
        self.assertTrue(result["experimental"])
        self.assertEqual(result["model_id"], MODEL_ID)
        self.assertEqual(result["status"], "inconclusive")
        self.assertEqual(result["assessment"], "Inconclusive media assessment.")
        self.assertEqual(result["score"], 0.4)
        self.assertIn("not a calibrated probability", result["score_type"])
        self.assertIsNone(result["risk"])
        self.assertIsNone(result["confidence"])
        self.assertEqual(result["frames_sampled"], 2)
        self.assertEqual(result["frames_processed"], 2)
        self.assertEqual(result["raw_model_output"]["aggregation"], "mean")
        self.assertEqual(result["face_detection"]["faces_detected"], 2)
        self.assertFalse(result["face_detection"]["cropping_applied"])

    def test_high_score_uses_qualified_non_verdict_assessment(self):
        with self.model_resources, self.face_detector, self.face_counts, patch(
            "modules.media_model._score_frame", side_effect=[0.8, 0.8]
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["status"], "indicators_observed")
        self.assertEqual(
            result["assessment"],
            "Experimental manipulation indicators observed.",
        )
        self.assertNotIn("fraudulent", result["assessment"].lower())
        self.assertIsNone(result["risk"])

    def test_no_detected_face_is_inconclusive_without_model_scoring(self):
        with self.model_resources, self.face_detector, patch(
            "modules.media_model._detect_face_count", return_value=0
        ), patch("modules.media_model._score_frame") as score:
            result = analyze_media(self.frames, media_type="video")

        score.assert_not_called()
        self.assertEqual(result["status"], "inconclusive")
        self.assertIsNone(result["score"])
        self.assertEqual(result["frames_processed"], 0)
        self.assertEqual(result["face_detection"]["faces_detected"], 0)

    def test_multiple_faces_are_counted_without_cropping(self):
        with self.model_resources, self.face_detector, patch(
            "modules.media_model._detect_face_count", side_effect=[2, 1]
        ), patch(
            "modules.media_model._score_frame", side_effect=[0.2, 0.3]
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["face_detection"]["faces_detected"], 3)
        self.assertEqual(result["face_detection"]["frames_with_faces"], 2)
        self.assertFalse(result["face_detection"]["cropping_applied"])

    def test_insufficient_video_frames_are_inconclusive(self):
        with patch("modules.media_model._load") as load:
            result = analyze_media([(0.0, object())], media_type="video")

        load.assert_not_called()
        self.assertEqual(result["status"], "inconclusive")
        self.assertIsNone(result["score"])
        self.assertEqual(result["frames_sampled"], 1)

    def test_single_image_can_be_assessed_when_face_is_detected(self):
        with self.model_resources, patch(
            "modules.media_model._load_face_detector",
            return_value=object(),
        ), patch(
            "modules.media_model._detect_face_count", return_value=1
        ), patch(
            "modules.media_model._score_frame", return_value=0.2
        ):
            result = analyze_media([(0.0, object())], media_type="image")

        self.assertEqual(result["status"], "no_indicators_detected")
        self.assertEqual(result["frames_processed"], 1)
        self.assertIsNone(result["risk"])

    def test_face_detector_failure_is_unavailable(self):
        with self.model_resources, patch(
            "modules.media_model._load_face_detector",
            side_effect=RuntimeError("weights unavailable"),
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["assessment"], "Media analysis unavailable.")
        self.assertIn("weights unavailable", result["error"])
        self.assertIsNone(result["score"])
        self.assertIsNone(result["risk"])

    def test_bundled_opencv_face_cascade_loads(self):
        self.assertFalse(_load_face_detector().empty())

    def test_frame_inference_failure_is_inconclusive(self):
        with self.model_resources, self.face_detector, self.face_counts, patch(
            "modules.media_model._score_frame", side_effect=RuntimeError("inference failed")
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["status"], "inconclusive")
        self.assertIn("inference failed", result["error"])
        self.assertIsNone(result["score"])
        self.assertIsNone(result["risk"])

    def test_invalid_frame_score_is_inconclusive(self):
        with self.model_resources, self.face_detector, self.face_counts, patch(
            "modules.media_model._score_frame", return_value=math.nan
        ):
            result = analyze_media(self.frames, media_type="video")

        self.assertEqual(result["status"], "inconclusive")
        self.assertIn("Invalid fake-class score", result["error"])
        self.assertIsNone(result["score"])

    def test_decode_failure_is_unavailable_and_missing_media_is_not_run(self):
        failed = analyze_media(
            [],
            media_type="video",
            extraction_error="Could not open video",
        )
        missing = analyze_media([], media_type=None)

        self.assertEqual(failed["status"], "unavailable")
        self.assertEqual(failed["assessment"], "Media analysis unavailable.")
        self.assertEqual(missing["status"], "not_run")
        self.assertIsNone(failed["risk"])
        self.assertIsNone(missing["risk"])


if __name__ == "__main__":
    unittest.main()
