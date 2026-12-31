# Celeb-DF full-test face-cropping comparison

- Dataset: official Celeb-DF v2 test list; 518 videos (178 real, 340 fake).
- Cohort SHA-256: `d96f572a54c0e5cddf3db07b81fbb81b2db1c16a64dcf1d8378a710abb8cfa0d` (identical manifest and exact same extracted frames scored in both experiments).
- Model: `prithivMLmods/deepfake-detector-model-v1`; max frames/video: 8; aggregation: `mean`; fixed threshold: 0.5.
- Threshold was not tuned on these evaluation results. Weights and training state were unchanged.

| Metric | A: full frame | B: MTCNN crop | B - A |
|---|---:|---:|---:|
| accuracy | 0.6680 | 0.6776 | 0.0097 |
| precision | 0.6641 | 0.6868 | 0.0228 |
| recall | 1.0000 | 0.9353 | -0.0647 |
| f1 | 0.7981 | 0.7920 | -0.0061 |
| roc-auc | 0.5192 | 0.6664 | 0.1472 |

## Confusion matrices

Rows are ground truth `[real, fake]`; columns are predicted `[real, fake]`.

- **A: full frame:** `[[6, 172], [0, 340]]`
- **B: MTCNN crop:** `[[33, 145], [22, 318]]`

## Fake-probability distributions by ground truth

| Experiment / class | n | Mean | Median | Std dev | Min | P25 | P75 | Max |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A full-frame / real | 178 | 0.8902 | 0.9346 | 0.1343 | 0.1558 | 0.8699 | 0.9696 | 0.9987 |
| A full-frame / fake | 340 | 0.9219 | 0.9383 | 0.0638 | 0.5565 | 0.8987 | 0.9624 | 0.9986 |
| B MTCNN / real | 178 | 0.6796 | 0.7596 | 0.2332 | 0.0162 | 0.5767 | 0.8468 | 0.9820 |
| B MTCNN / fake | 340 | 0.7976 | 0.8426 | 0.1544 | 0.1172 | 0.7470 | 0.9010 | 0.9824 |

## Failures and limitations

- Video/frame-extraction failures: A 0; B 0.
- Inference errors: A 0; B 0.
- MTCNN loaded: True; actually cropped frames: 4141; unchanged-frame fallbacks: 3. The crop implementation selects the largest detected face with 20% padding and falls back to the full frame when no face is found.

## Interpretation

The result is mixed, not a blanket performance improvement: cropping improved accuracy by 0.97 percentage points and ROC-AUC by 0.1472, and reduced real-video false positives from 172 to 145. However, fake recall fell from 1.0000 to 0.9353 and F1 fell from 0.7981 to 0.7920 at the unchanged threshold. Cropping improves score separation/ranking here, but misses more fake videos at the existing operating point.

Both settings still falsely classify most real videos as fake (172/178 full-frame; 145/178 cropped). Fake-class softmax scores are not calibrated probabilities; MTCNN uses only the largest detected face, and 3 frames had no crop and used the full frame. This single, class-imbalanced Celeb-DF test cohort does not establish generalization to other datasets.

Detailed per-video probabilities, predictions, frame probabilities, sample hashes, failures, and inference errors are in the two JSON files.
