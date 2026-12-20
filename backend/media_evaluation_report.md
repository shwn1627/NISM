# Deepfake model evaluation report

## Status

**Performance evaluation not run.** The repository contains five media fixtures under `test/`, but no labelled manifest or documented dataset provenance. `broken.png` and `fake.mp4` are error-handling fixtures; `promo_simulated.png`, `synthetic_scene.jpg`, and `test_video.mp4` are not labelled as independent, real or manipulated test samples. They cannot support accuracy or threshold claims.

Accordingly, accuracy, precision, recall, F1, false-positive rate, confusion matrices, and inference time for labelled data are **not available**. No labels have been inferred from filenames, and no dataset has been downloaded.

## Model and inference pipeline inspected

- Model: [`prithivMLmods/deepfake-detector-model-v1`](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1), an experimental SigLIP image classifier.
- The model card declares Apache-2.0 for the model and lists `prithivMLmods/OpenDeepfake-Preview` as its training dataset. The dataset's own terms were not independently established here.
- The published model card reports 94.44% accuracy on 19,999 samples. This is the model author's result, not a NiveshaQ evaluation and not independently reproduced.
- The repository config maps class 0 to `Fake` and class 1 to `Real` ([model config](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1/raw/main/config.json)).
- Frames are sampled at most every 1.5 seconds, up to 24 frames per video. OpenCV BGR frames are converted to RGB and passed through the Hugging Face image processor; its current config resizes to 224x224, rescales to [0,1], and normalizes with mean/std 0.5 ([processor config](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1/raw/main/preprocessor_config.json)).
- Softmax output at the configured fake-class index is the raw fake score. It is not treated as a calibrated probability.
- The existing per-frame indicator threshold is 0.5. The module averages frame scores for its risk contribution; status thresholds are 0.4 for `inconclusive` and 0.7 for `potentially_manipulated`. These thresholds have not been tuned on NiveshaQ data.

## Unlabelled runtime smoke check (not a performance evaluation)

The cached model loaded on Apple MPS with `fake_index=0` and `id2label={0: Fake, 1: Real}`. One invocation on `synthetic_scene.jpg` (1 frame) returned `low_signal`, risk contribution 17/100, confidence 0.829, and about 872 ms. One invocation on `test_video.mp4` (6 sampled frames) returned `low_signal`, risk contribution 32/100, confidence 0.685, and about 175 ms. The timers began after model loading and frame extraction; these single-run timings are not representative averages.

These are unlabelled demo fixtures, not independent test samples. The output scores cannot establish whether the predictions were correct. During model loading, Transformers also warned that the model's BOS/EOS token IDs exceed the text vocabulary size; image inference completed, but this configuration warning should be reviewed before production use.

## Dataset access and licensing notes

- Meta's [DFDC dataset page](https://ai.meta.com/datasets/dfdc/) describes the preview and full datasets, notes that its actors agreed to use and manipulation of their likenesses, and requires AWS account setup for access. The applicable download/use terms still need to be reviewed and accepted before use.
- The [FaceForensics++ benchmark page](https://kaldir.vc.in.tum.de/faceforensics_benchmark/) provides benchmark information, but that page alone does not establish dataset download or redistribution rights. Obtain and review the dataset's current terms before use.
- No samples from either dataset were downloaded or copied into this repository.

## Reproducible evaluation harness

`backend/evaluate_media.py` accepts a labelled CSV manifest with these columns:

`sample_id,path,label,group_id,condition,split,source,source_license`

Use `label` values `real`/`fake`, `split` values `development`/`test`, and `condition=original` for originals. Give each original and its compressed derivatives the same `group_id`; use a descriptive condition such as `jpeg_q50` or `reencoded_800kbps` for each derivative. Record the source and applicable license/terms for every sample.

The harness prevents the same original group from crossing development/test splits, requires at least 20 distinct original test samples per class, and requires a compressed counterpart for every held-out original. It uses the existing 0.5 threshold without tuning, then reports original, compressed, and overall held-out metrics. Failed files remain in `predictions.csv` with an error and are excluded from scored metrics.

After obtaining an appropriately licensed and labelled dataset, run from `backend/`:

```bash
python evaluate_media.py path/to/manifest.csv --output-dir media_evaluation
```

The run writes `report.md` and per-file `predictions.csv` to the chosen output directory.

## Limitations and next steps

- The evaluation is blocked on a properly licensed, labelled dataset with at least 20 independent real and 20 independent manipulated test originals, plus matched compressed versions.
- If threshold tuning is needed, create a separate development split and choose the threshold there before evaluating the held-out test split. Do not select a threshold from the test results.
- The detector is image-focused, samples only selected video frames, and may be affected by compression, image quality, face content, and domain shift.
- Review the dataset's terms and provide or approve the exact dataset and manifest before running performance evaluation.
