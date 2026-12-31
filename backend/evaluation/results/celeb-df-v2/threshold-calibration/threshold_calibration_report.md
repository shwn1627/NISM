# Threshold calibration and validation report

## Executive summary

Calibration used a separate 75-video Celeb-DF identity holdout; the historical 518-video test predictions were not used to compute the sweep or select thresholds. No model weights, production threshold, or inference code were changed.

No product safety target was provided and the user was unavailable to clarify. For a provisional analysis only, the selection rule is fake-video recall ≥95% on validation, then lowest real-video FPR; ties prefer higher recall, then the higher threshold. This rule is not user-approved and does not change the production threshold.

## Phase A — Score semantics

- Saved video field `fake_probability` and frame field `frame_fake_probabilities` are mean-aggregated **softmax probabilities** over classifier logits, not logits. These are model scores and are not calibrated probabilities.
- The model config maps class index 0 to `Fake` and 1 to `Real`; inference uses fake index 0. Ground-truth positive label is fake (`y_true_fake=1`).
- Both baseline files use 8 sampled frames/video, mean aggregation and threshold 0.5; their frame-score means match the stored video score within rounding. The same 8 extracted frames were reused for both validation arms.

## Phase B — Validation cohort and leakage checks

- Dataset inventory: Celeb-DF v2 has 590 `Celeb-real`, 5,639 `Celeb-synthesis`, and 300 `YouTube-real` videos. The only split list found is `List_of_testing_videos.txt` (518 listed files); no separate validation split or DFDC-labelled dataset was present. The local ZIP archives contain Celeb-DF only.
- Constructed a deterministic identity holdout from non-test `Celeb-real` and `Celeb-synthesis` videos whose path identity tokens are exclusively 59, 60, or 61. All available videos for those IDs were assigned to validation: 30 real and 45 fake. No exact video path and no parsed identity token overlaps the 518-video test cohort (overlap count 0). The identity tokens were checked across both source/target IDs in fake filenames.
- Validation manifest SHA-256: `75b01d3a1f7d050bf1a9dd124bc36af7936d5ceccf78d9fa7a28df884197e292`; official test-list SHA-256: `07063d46206e011aef9d1ad8d1854f5b87ae519ba6e452b897cc528c3dcfcdc0`. No random split or per-video resampling was used.
- This is a small, same-dataset identity holdout, not an independent benchmark. The pretrained model’s training-data provenance was not verified; possible exposure to Celeb-DF or these non-test identities cannot be ruled out.

## Phase C — Threshold sweep and curves

- Evaluated thresholds 0.10–0.90 inclusive, step 0.01 (81 values per arm). The CSV contains accuracy, precision, recall, specificity, FPR, FNR, F1, balanced accuracy, and confusion counts at every grid value.
- ROC and precision-recall curve points were computed from validation video-level fake scores for each configuration. SVG plots are included; a marker is shown only where the provisional recall constraint is met.
- Validation ROC-AUC / average precision: full-frame 0.5915 / 0.6428; MTCNN 0.5756 / 0.6320.
- The validation ROC-AUC ordering (full-frame slightly higher) differs from the historical test-set ordering. With this small three-identity holdout, neither ordering should be treated as stable.

### Fixed 0.50 threshold on validation

| Configuration | Accuracy | Precision | Recall | Specificity | FPR | FNR | F1 | Balanced accuracy | TP / FP / TN / FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full_frame | 0.6133 | 0.6081 | 1.0000 | 0.0333 | 0.9667 | 0.0000 | 0.7563 | 0.5167 | 45/29/1/0 |
| mtcnn | 0.4400 | 0.6154 | 0.1778 | 0.8333 | 0.1667 | 0.8222 | 0.2759 | 0.5056 | 8/5/25/37 |

### Provisional threshold recommendations

| Configuration | Selected threshold | Accuracy | Precision | Recall | Specificity | FPR | FNR | F1 | Balanced accuracy | TP / FP / TN / FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| full_frame | 0.74 | 0.6533 | 0.6418 | 0.9556 | 0.2000 | 0.8000 | 0.0444 | 0.7679 | 0.5778 | 43/24/6/2 |
| mtcnn | No grid threshold meets recall ≥95% | — | — | — | — | — | — | — | — | — |

MTCNN does not have a threshold recommendation under the stated 95% recall constraint: its highest grid recall is 0.9111 (41/45 fakes), attained at thresholds 0.10–0.13. Among those, 0.13 has the lowest FPR (0.8000; 24/30 real videos still called fake). As a different, non-safety-qualified reference, the grid point with maximum balanced accuracy is 0.25 (balanced accuracy 0.6167, recall 0.7333, specificity 0.5000, FPR 0.5000); it does not meet the recall floor and is not recommended.

Compared with 0.50 **on this validation cohort only**, the selected threshold comparisons are:

- **full_frame:** threshold 0.74 vs. 0.50; FPR 0.9667 → 0.8000 (29 → 24 false positives), recall 1.0000 → 0.9556 (0 → 2 missed fakes).
- **mtcnn:** no threshold meets the recall floor. The best available grid recall is 0.9111 at 0.13, with FPR 0.8000 (24 FP, 6 TN, 41 TP, 4 FN); this is not a qualifying recommendation.

### Historical test-set reference (not used for calibration)

At its unchanged 0.50 threshold, the historical test JSONs report full-frame accuracy 0.6680, recall 1.0000, specificity 0.0337, balanced accuracy 0.5169; MTCNN accuracy 0.6776, recall 0.9353, specificity 0.1854, balanced accuracy 0.5603. These figures are included only as historical context. No test score, metric, ROC/PR point, or error identity was used in the validation sweep or selection.

## Phase D — Interpretation, safety and limitations

- The provisional 95% recall floor prioritizes not missing fake videos, then reduces real-video false alarms among qualifying thresholds. It is an explicit pragmatic default, not an approved product risk target. The threshold candidates should not be deployed without product-owner approval.
- On the identity holdout, MTCNN recall at 0.50 is only 0.1778, versus 0.9353 in the historical test result. Its best recall anywhere in the requested sweep is 0.9111, so this cohort does not support a threshold meeting the chosen recall floor. The gap may reflect identity/domain shift, model-data exposure, or other cohort-specific effects; it is not evidence that one configuration is universally better.
- This validation holdout has only 30 real and 45 fake videos. FPR changes in 3.33-point increments and recall in 2.22-point increments; one video changes the rate materially. Threshold estimates and curves are therefore high-variance, with only three held-out identities.
- The cohort comes from the same benchmark distribution as the historical test cohort, and training-data overlap is unknown. Results cannot establish cross-dataset generalization or that the detector has not seen these identities/videos during training.
- A safety target should be specified (recall floor, acceptable real FPR, or relative costs) before adopting a threshold. A larger independent validation set and confidence intervals are recommended; no production setting was altered.

## Saved artifacts

- Validation scores and sampled frame scores: [threshold_validation_scores.json](./threshold_validation_scores.json).
- Full 81-point-per-arm sweep: [threshold_sweep.csv](./threshold_sweep.csv).
- Curve points: [roc_curve_data.csv](./roc_curve_data.csv) and [precision_recall_curve_data.csv](./precision_recall_curve_data.csv).
- Plots: [ROC SVG](./threshold_calibration_roc.svg) and [precision-recall SVG](./threshold_calibration_precision_recall.svg).
- Historical test JSONs were not modified: [full-frame](../celeb_df_fulltest_exp_a_fullframe.json), [MTCNN](../celeb_df_fulltest_exp_b_mtcnn.json).
