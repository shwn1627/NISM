# DFDC generalization evaluation

## Executive summary

The local DFDC directory contains extracted 128×128 PNG frame sequences, not original videos, and contains no metadata or source MP4s. We evaluated 152 filename groups (76 real, 76 fake), sampling 8 available frames per group, with the existing detector in full-frame and MTCNN modes. Labels come from the `real/` and `fake/` parent folders.

Primary DFDC metrics use the unchanged production threshold 0.50 in both arms, for a like-threshold comparison with Celeb-DF. The preceding calibration produced only a provisional, unapproved full-frame 0.74 candidate; that result is shown separately. MTCNN had no candidate meeting the calibration recall floor, so its threshold remains 0.50. Neither production settings nor model weights were changed.

## Dataset preparation and sample

- Dataset root: `/Users/varda/Desktop/NISM/dataset/DFDC`.
- Inventory: 759 real PNG frames grouped into 76 filename-stem sequences; 2,986 fake PNG frames grouped into 305 sequences. Groups have 2–18 available frame files; sampled frame indices are evenly spaced over numerically ordered filenames.
- The directory has no MP4/MOV files and no `metadata.json`, CSV, or official split file. Source duration, video resolution, original metadata labels, manipulation method, and source/original links cannot be recovered. Stored frame dimensions are 128×128 RGB.
- Label rule: parent folder `real`→real/0; `fake`→fake/1. This uses explicit directory labeling, not model inference. Original DFDC metadata is unavailable to independently verify label provenance.
- Full local corpus checks: 3745 PNGs decoded, 0 corrupt files, 0 exact content duplicates, and no sequence IDs shared across the two label folders. Variable group frame counts cannot be checked against expected video lengths without metadata.
- Subset: all 76 real sequence IDs plus 76 of 305 fake sequence IDs sampled without replacement using Python `random.Random(20261230)`; deterministic group-level selection, then stable sort. 8 frames/sequence. Exact subset manifest SHA-256: `99b81f5ab833c47341e48b5f64d809e9b6960fdee9bba8920e72177b1c48aa89`.
- Sequence IDs keep frame files together, and no selected frame is split independently. Pairing between a real source and a manipulated video cannot be verified without DFDC source metadata; differing stems could still be related or near-duplicates. Accordingly this is not a source-pair-controlled holdout.

## Model pipeline and score interpretation

- Model: `prithivMLmods/deepfake-detector-model-v1`. Model config maps output index 0 to Fake and index 1 to Real; the positive ground-truth class is fake.
- Per-frame scores are fake-class softmax probabilities over model logits (not calibrated probabilities). Per-group score is the arithmetic mean of its frame scores; saved values were checked against the mean.
- Existing `predict_frames_fake_prob` preprocessing/inference was reused. The MTCNN-enabled local checkout at `/Users/varda/Desktop/NISM/backend` was used because the active workspace copy of `media_model.py` does not accept `crop_faces`; its model ID and crop implementation match the previously evaluated MTCNN checkout. Full-frame uses `crop_faces=False`; MTCNN uses the existing `crop_face` path with largest detected face and its current fallback behavior. No source code was changed. Samples are extracted image sequences rather than decoded raw video, so this does not reproduce source-video decode quality.
- Frame budget 8; mean aggregation. No DFDC threshold sweep or tuning was performed.
- All sampled fake scores fell below 0.50 in both arms (full-frame maximum 0.4689; MTCNN maximum 0.4651), so both configurations classified all 76 fake groups as real. Score distributions: full-frame mean fake score 0.1137 on real and 0.1097 on fake groups; MTCNN 0.1070 on real and 0.1081 on fake groups. The threshold failure is accompanied by near-chance ROC-AUC, not just a threshold mismatch.

## Results at fixed threshold 0.50

Confusion matrix convention: `[[TN, FP], [FN, TP]]`.

| Configuration | n (real/fake) | Accuracy | Precision | Recall | Specificity | FPR | FNR | F1 | Balanced accuracy | ROC-AUC | TP/FP/TN/FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Full-frame | 76/76 | 0.5000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 | 0.4671 | 0/0/76/76 |
| MTCNN | 76/76 | 0.5000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 | 0.4797 | 0/0/76/76 |

### Previously calibrated full-frame candidate 0.74 (not production)

At 0.74 on DFDC: accuracy 0.5000, precision 0.0000, recall 0.0000, specificity 1.0000, FPR 0.0000, FNR 1.0000, F1 0.0000, balanced accuracy 0.5000 (TP/FP/TN/FN 0/0/76/76). It is reported as a preselected candidate, not recommended or adopted based on DFDC.

## Operational and ranking measures

| Configuration | Mean inference time/group | Frame-sequence group failures | Frame decode failures | Face detection failures | True fallback frames | Groups with no effective crop |
|---|---:|---:|---:|---:|---:|---:|
| Full-frame | 133.5 ms | 0 | 0 | n/a | 0 | n/a |
| MTCNN | 171.6 ms | 0 | 0 | 11 | 11 | 80 |

- MTCNN audit: detector available on all 1,199 sampled frames; 170 produced an effective spatial crop; 1,018 detections produced boxes spanning the entire 128×128 input (so the crop operation made no spatial change); 11 frames had no detected face and fell back to the original image; detector exceptions: 0. In 80/152 groups, none of the sampled frames had an effective spatial crop. The earlier same-size-output counter conflated full-frame-sized detections with actual no-face fallback; the corrected counts above are based on detector boxes and crop bounds.
- No frame-sequence group inference/decode failures occurred. Original source-video decode failures are not applicable because this download contains no source videos.
- ROC-AUC / average precision (threshold independent): full-frame 0.4671 / 0.5164; MTCNN 0.4797 / 0.5311.

## Comparison with historical Celeb-DF v2 at 0.50

Celeb-DF results below are the preserved official 518-video test results. This table uses the common threshold 0.50; the separate 0.74 candidate above is not used for the cross-dataset primary comparison.

| Dataset/configuration | n real/fake | Accuracy | Precision | Recall | Specificity | FPR | F1 | Balanced accuracy | ROC-AUC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Celeb-DF full-frame | 178/340 | 0.6680 | 0.6641 | 1.0000 | 0.0337 | 0.9663 | 0.7981 | 0.5169 | 0.5192 |
| DFDC full-frame | 76/76 | 0.5000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.5000 | 0.4671 |
| Celeb-DF MTCNN | 178/340 | 0.6776 | 0.6868 | 0.9353 | 0.1854 | 0.8146 | 0.7920 | 0.5603 | 0.6664 |
| DFDC MTCNN | 76/76 | 0.5000 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 | 0.5000 | 0.4797 |

### Interpretation

- At the shared 0.50 threshold, performance drops sharply on this DFDC frame-sequence subset: recall falls from 1.0000 to 0.0000 for full-frame and from 0.9353 to 0.0000 for MTCNN; ROC-AUC falls from 0.5192 to 0.4671 and 0.6664 to 0.4797, respectively. Both DFDC arms call every group real. Their zero FPR is therefore not an improvement in useful detection; it comes with 100% fake-video miss rate.
- MTCNN is not meaningfully better at the fixed threshold: it also predicts all real, and its ROC-AUC is only 0.0126 higher than full-frame (0.4797 vs. 0.4671), with both below chance on this small sample. This does not establish a general ranking between the two configurations.
- Use balanced accuracy, ROC-AUC and class-wise rates rather than accuracy alone. DFDC here is balanced and Celeb-DF is fake-heavy, and DFDC uses 128×128 extracted frame images instead of raw videos. This is a descriptive cross-dataset comparison with substantial input and cohort confounds.
- The tabulated false-positive rates and recalls show whether false alarms increased or fake detection declined at 0.50. Sampling uncertainty is substantial: one error changes either class rate by 1/76 = 1.32 percentage points.
- Compare both methods at 0.50 for a like-threshold comparison. ROC-AUC is threshold-independent; performance of MTCNN at the operating point does not establish that cropping is generally better or worse.
- Manipulation-method metadata is absent, so sensitivity to particular manipulation types cannot be assessed. Differences may be due to DFDC composition, upstream resizing/cropping, unknown frame extraction, or compression rather than manipulation method alone.
- Training-data provenance of the pretrained model was not verified; overlap with DFDC cannot be excluded. No claim of generalization to all real-world video is warranted.

## Recommendation

The current model is **not suitable for further integration as a deepfake decision signal based on this result**: it detected none of the 76 fake groups at either the current 0.50 threshold or the prior full-frame 0.74 candidate, and its ROC-AUC was below 0.50 in both configurations. Keep it out of production decisions pending a valid evaluation. However, this proxy dataset cannot justify choosing between fine-tuning and replacement: the files are extracted frames, source-pair metadata and label provenance are missing, and training overlap is unknown. First obtain original DFDC videos and official metadata, then repeat a source-pair-aware held-out evaluation on more than one independent dataset before deciding whether to fine-tune or replace the model. No production code or threshold was changed; await approval before any change.

## Saved artifacts

- [Evaluation JSON with per-group and per-frame scores](./dfdc_evaluation.json).
- [Exact sampled manifest](./dfdc_manifest.csv); [metric summary CSV](./dfdc_metric_summary.csv); [confusion matrix CSV](./dfdc_confusion_matrix.csv).
- [ROC points](./dfdc_roc_curve_data.csv); [precision-recall points](./dfdc_precision_recall_curve_data.csv).
- Plots: [ROC](./dfdc_roc.svg), [precision-recall](./dfdc_precision_recall.svg), [confusion matrix](./dfdc_confusion_matrix.svg).
- Existing Celeb-DF evaluation outputs were read only and preserved.
