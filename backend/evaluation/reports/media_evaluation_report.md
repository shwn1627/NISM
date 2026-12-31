# Deepfake model evaluation report

## Status

This report preserves the initial pre-benchmark model inspection. Its original “performance evaluation not run” status is historical and has been superseded by the saved benchmark reports:

- [Celeb-DF v2 paired evaluation](../results/celeb-df-v2/celeb_df_fulltest_comparison_report.md)
- [Celeb-DF diagnostic analysis](../results/celeb-df-v2/media_diagnostic_report.md)
- [DFDC frame-group evaluation](../results/dfdc/dfdc_evaluation_report.md)
- [Threshold calibration](../results/celeb-df-v2/threshold-calibration/threshold_calibration_report.md)

The repository stores evaluation outputs and manifests, not the original benchmark datasets. The fixtures now live in `backend/tests/fixtures/media/`; they are not labelled independent real/fake evaluation samples.

## Model and inference pipeline inspected

- Model: [`prithivMLmods/deepfake-detector-model-v1`](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1), an experimental SigLIP image classifier.
- The model card declares Apache-2.0 for the model and lists `prithivMLmods/OpenDeepfake-Preview` as its training dataset. The dataset's own terms were not independently established here.
- The published model card reports 94.44% accuracy on 19,999 samples. This is the model author's result, not a NiveshaQ evaluation and not independently reproduced.
- The repository config maps class 0 to `Fake` and class 1 to `Real` ([model config](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1/raw/main/config.json)).
- Frames are sampled at most every 1.5 seconds, up to 24 frames per video. OpenCV BGR frames are converted to RGB and passed through the Hugging Face image processor; its current config resizes to 224x224, rescales to [0,1], and normalizes with mean/std 0.5 ([processor config](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1/raw/main/preprocessor_config.json)).
- Softmax output at the configured fake-class index is the raw fake score. It is not treated as a calibrated probability.
- The original per-frame indicator threshold is 0.5; historical status bands use 0.4 and 0.7. These are not calibrated thresholds. The current integrated media assessment exposes an experimental score, sets `risk` and `confidence` to null, and is excluded from overall fraud-risk aggregation.

## Unlabelled runtime smoke check (not a performance evaluation)

The cached model loaded on Apple MPS with `fake_index=0` and `id2label={0: Fake, 1: Real}`. One invocation on `synthetic_scene.jpg` (1 frame) returned `low_signal`, historical risk contribution 17/100, confidence 0.829, and about 872 ms. One invocation on `test_video.mp4` (6 sampled frames) returned `low_signal`, historical risk contribution 32/100, confidence 0.685, and about 175 ms. These measurements predate the current risk separation. The timers began after model loading and frame extraction; these single-run timings are not representative averages.

These are unlabelled demo fixtures, not independent test samples. The output scores cannot establish whether the predictions were correct. During model loading, Transformers also warned that the model's BOS/EOS token IDs exceed the text vocabulary size; image inference completed, but this configuration warning should be reviewed before production use.

## Dataset access and licensing notes

- Meta's [DFDC dataset page](https://ai.meta.com/datasets/dfdc/) describes the preview and full datasets, notes that its actors agreed to use and manipulation of their likenesses, and requires AWS account setup for access. The applicable download/use terms still need to be reviewed and accepted before use.
- The [FaceForensics++ benchmark page](https://kaldir.vc.in.tum.de/faceforensics_benchmark/) provides benchmark information, but that page alone does not establish dataset download or redistribution rights. Obtain and review the dataset's current terms before use.
- No samples from either dataset were downloaded or copied into this repository.

## Reproducible evaluation harness

The current command-line evaluator is `backend/evaluation/scripts/evaluate_media.py`. Run it from `backend/` with a Celeb-DF v2 dataset directory:

```bash
python -m evaluation.scripts.evaluate_media \
  --dataset-dir /path/to/Celeb-DF-v2 \
  --max-frames 8 \
  --aggregation mean \
  --threshold 0.5 \
  --output evaluation/results/celeb-df-v2/run.json
```

The script writes per-video predictions and summary metrics to the requested JSON. Manifest validation and grouped scoring helpers remain in the module for tests and programmatic use; the current CLI is directory-based.

## Limitations and next steps

- The available Celeb-DF evidence has poor specificity; the DFDC artifacts represent extracted frame groups, not original source videos. Obtain and evaluate original DFDC videos and metadata before drawing source-video generalization conclusions.
- Future evaluation needs a larger, independently sourced and properly licensed labelled test cohort, with source/identity separation.
- If threshold tuning is needed, create a separate development split and choose the threshold there before evaluating the held-out test split. Do not select a threshold from the test results.
- The detector is image-focused, samples only selected video frames, and may be affected by compression, image quality, face content, and domain shift.
- Review the dataset's terms and provide or approve the exact dataset and manifest before running performance evaluation.
