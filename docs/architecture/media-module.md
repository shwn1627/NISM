# Experimental Media Analysis Component

## Purpose and safety boundary

NiveshaQ retains the Hugging Face model `prithivMLmods/deepfake-detector-model-v1` as an **experimental media-analysis component**. It is not a validated deepfake detector and must not independently determine whether a promotion or investment is fraudulent.

The media result is returned separately from the overall investment-fraud risk result. The media model has **zero weight** in risk aggregation, is not included in evidence-coverage or missing-risk-check calculations, and cannot trigger risk escalation. The identity, investment-language, and platform checks remain the only modules contributing to overall risk.

The frontend shows this notice with every saved media assessment:

> Experimental media analysis: This model has not demonstrated reliable cross-dataset performance. Its output is informational only and should not be interpreted as proof that a video is authentic or manipulated.

“No manipulation indicators detected” is not evidence that media is authentic.

## Model and score interpretation

- **Model ID:** `prithivMLmods/deepfake-detector-model-v1`
- **Model type:** Hugging Face image classifier; not a temporal video model.
- **Weights:** Existing Hugging Face weights are used unchanged. No fine-tuning or replacement is performed by this component.
- **Positive class:** Fake/manipulated class, selected from model configuration when possible (fallback index 0).
- **Frame output:** Softmax output for the fake class, derived from classification logits.
- **Video score:** Arithmetic mean of successfully processed frame-level fake-class softmax outputs.
- **Calibration:** Scores are not demonstrated to be calibrated probabilities. The API calls this value a `score`, sets `risk` and `confidence` to `null`, and exposes its score type.

The status bands preserve the existing thresholds in `media_model.py`: frame-level indicator threshold 0.50, inconclusive band starting at mean 0.40, and “Experimental manipulation indicators observed” at mean 0.70 or higher. These are display bands only; they are not validated decision thresholds and do not change the overall fraud score.

## Sampling and preprocessing

The combined endpoint continues to use [`media_utils.py`](../../backend/media_utils.py) for model input:

- **Images:** One BGR image frame at timestamp 0.
- **Videos:** OpenCV reads frames sequentially, retaining one every 1.5 seconds, up to 24 sampled frames. The step is derived from the reported video FPS, with a 25 FPS fallback.
- **OCR:** Video OCR has its own separate limit of up to 6 evenly spaced PIL frames. It does not set or alter the media-model sampling configuration.
- **Model preprocessing:** Each original full BGR frame is converted to RGB, wrapped as a PIL image, and passed through the model's Hugging Face `AutoImageProcessor`.
- **Aggregation:** Mean of the fake-class frame scores. No top-k, max, or voting aggregation is used by `analyze_media`.

There is no face crop. A face-presence check gates inference and provides counts, but the original, unchanged full frames are passed to the deepfake model. This preserves the current model input, frame sampling, and aggregation.

## Face-presence check

The backend's previous OpenCV 5.1 wheel does not expose `CascadeClassifier`, while `facenet-pytorch` 2.6.0 requires Torch <2.3 and Pillow <10.3, which conflict with the backend's Torch 2.16/Python 3.14/Pillow 13 environment. The OpenCV dependency is therefore pinned to 4.14.0.94, which has a Python 3.14-compatible macOS wheel and the Haar API. This changes no model weights, frame sampling, face cropping, or model input.

- Cascade asset: [`haarcascade_frontalface_default.xml`](../../backend/assets/haarcascade_frontalface_default.xml), pinned from OpenCV 4.11.0.
- License: Apache-2.0; a copy is included at [`LICENSE-OpenCV.txt`](../../backend/assets/LICENSE-OpenCV.txt).
- Detector settings: `scaleFactor=1.1`, `minNeighbors=5`, and `minSize=(20, 20)`.
- The cascade counts detections by sampled frame. It does not select a face, crop, resize, or otherwise alter model inputs.
- If no face is detected in any sampled frame, the media assessment is inconclusive and model inference is skipped.

Haar detection can miss faces, especially with profile poses, small faces, occlusion, low resolution, or unusual lighting. A no-face outcome therefore means **the face gate did not detect a usable face**, not that the media is real. If the cascade cannot load or run, the assessment is unavailable.

## Assessment and error handling

| Situation | Media status | Assessment |
| --- | --- | --- |
| No media submitted | `not_run` | No media was submitted. |
| Unsupported media type, corrupt/decode failure, model initialization failure, face-check failure | `unavailable` | Media analysis unavailable. |
| Fewer than 2 sampled/processed video frames (or fewer than 1 image frame) | `inconclusive` | Inconclusive media assessment. |
| No face detected in all sampled frames | `inconclusive` | Inconclusive media assessment. |
| Frame inference error or non-finite/out-of-range score | `inconclusive` | Inconclusive media assessment. |
| Mean score below 0.40 | `no_indicators_detected` | No manipulation indicators detected by the experimental model. |
| Mean score from 0.40 up to (but not including) 0.70 | `inconclusive` | Inconclusive media assessment. |
| Mean score at least 0.70 | `indicators_observed` | Experimental manipulation indicators observed. |

Partial model inference is not reported as a complete score: a frame inference failure returns an inconclusive assessment and no video-level score. Uploads over the existing 50 MB limit remain rejected. Unsupported, empty, or unreadable media can be saved as an unavailable media assessment so supplied text and URL checks can still run.

## Backend response

The media module preserves the `module_result()` envelope. A successful assessment includes fields like:

```json
{
  "module": "media",
  "status": "inconclusive",
  "experimental": true,
  "model_id": "prithivMLmods/deepfake-detector-model-v1",
  "score": 0.51,
  "score_type": "mean fake-class softmax output; not a calibrated probability",
  "assessment": "Inconclusive media assessment.",
  "risk": null,
  "confidence": null,
  "raw_model_output": {
    "frame_fake_class_scores": [0.47, 0.55],
    "aggregation": "mean"
  },
  "frames_sampled": 2,
  "frames_processed": 2,
  "face_detection": {
    "method": "OpenCV Haar cascade",
    "status": "completed",
    "frames_checked": 2,
    "frames_with_faces": 2,
    "faces_detected": 2,
    "detections_per_frame": [1, 1],
    "cropping_applied": false
  },
  "processing_duration_ms": 0.0,
  "indicators": [],
  "limitations": []
}
```

For compatibility, the result remains at `modules.media`; new reports also include the same object under top-level `media_assessment`. The new top-level field makes the separation explicit without removing the existing module key.

## Overall fraud-risk aggregation

`risk.aggregate()` processes only identity, investment, and platform results. It ignores media even if a media result is accidentally supplied with a numeric `risk` value.

```text
WEIGHTS = {
  media: 0.00,
  identity: 0.25,
  investment: 0.25,
  platform: 0.15
}
```

The three fraud-risk weights retain their previous relative proportions and are normalized over the checks that ran. The aggregate response lists `media` in `excluded_modules`; media is not listed as a missing fraud-risk check and cannot participate in the strong-signal escalation rule. The media result and overall risk therefore remain distinct concepts in the API and UI.

## Frontend and saved reports

- The overall coverage strip, risk summary, and fraud-check list show only identity, investment, and platform.
- Experimental media is displayed in a separate neutral notice card, including assessment, model ID, raw score label, frames sampled/processed, face-detection counts, indicators, processing duration, and limitations.
- The media score is explicitly labeled as an uncalibrated fake-class softmax score, not a probability of fraud.
- The component does not display “genuine,” “authentic,” “definitely fake,” or “fraudulent” conclusions.
- New report JSON stores `media_assessment` and `modules.media`; report creation and retrieval continue through the existing report store.
- Older reports without `media_assessment` remain readable. The UI derives a qualified informational display from their legacy `modules.media` fields and warns that their historical overall score may have included media. It does not recompute or silently rewrite that saved score.

## Existing evaluation evidence

These numbers are historical evaluation outputs, not guarantees about this integrated component:

### Celeb-DF v2

The paired historical evaluation covered 518 official test videos (178 real, 340 fake), with 8 frames/video, mean aggregation, and threshold 0.5.

| Configuration | ROC-AUC | Accuracy | Fake recall | Specificity | False-positive rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full-frame | 0.5192 | 0.6680 | 1.0000 | 0.0337 | 0.9663 |
| Historical MTCNN face-crop experiment | 0.6664 | 0.6776 | 0.9353 | 0.1854 | 0.8146 |

Both had very high false-positive rates; MTCNN reduced false positives but introduced 22 false negatives. The integrated component does **not** reproduce the historical MTCNN crop arm: it uses a Haar presence gate and full-frame model input.

### DFDC frame-group proxy

The available material was extracted 128x128 PNG frame groups, not original DFDC videos or metadata. A deterministic sample of 76 real and 76 fake groups was evaluated. At threshold 0.5, both historical full-frame and MTCNN configurations had zero fake recall; their ROC-AUCs were 0.4671 and 0.4797. This proxy experiment cannot establish source-video generalization.

Neither benchmark supports a claim that the model is a reliable deepfake detector. See the existing baseline, diagnostic, threshold calibration, and DFDC evaluation reports for their complete methods and limitations.

## Future improvement possibilities

1. Replace the Haar gate only after choosing a face detector compatible with the supported Python/Torch matrix and validating its licensing, runtime, and missed-face behavior.
2. Evaluate the integrated full-frame pipeline on original videos with a source/identity-disjoint development cohort and an untouched test cohort. Do not use the historical Celeb-DF test set to tune thresholds.
3. Measure calibration, uncertainty, subgroup performance, and error rates on real deployment-like media before considering any user-facing interpretation.
4. Evaluate temporal video models or additional independently tested models in the same fixed pipeline. Any replacement or fine-tuning requires separate approval, new data governance, and a leakage audit.
