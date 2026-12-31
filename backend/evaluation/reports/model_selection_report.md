# NiveshaQ Deepfake Model Selection Report

## Executive summary

**Recommendation: A — retain `prithivMLmods/deepfake-detector-model-v1` only as an experimental, non-decisive media signal. Do not treat it as production-ready, and do not fine-tune or replace it yet.**

The model's performance is not dependable enough for an authenticity decision. On the 518-video Celeb-DF v2 test cohort, its full-frame ROC-AUC is 0.519 and its false-positive rate at the existing 0.5 threshold is 96.6%. MTCNN raises test ROC-AUC to 0.666 and lowers the false-positive count, but still has an 81.5% false-positive rate and misses 22 of 340 fake videos. A small, identity-held-out Celeb-DF threshold cohort produces a different ranking of the two pipelines and very poor recall for MTCNN. On the available DFDC material, which is **PNG frame groups rather than original videos**, both pipelines score all 76 sampled fake groups below 0.5; ROC-AUC is below 0.5.

These results support neither broad generalization nor a reliable operating threshold. MTCNN is not a consistent remedy. The model can remain useful for controlled experiments or as one explicitly uncertain signal in a human-reviewed workflow, but must not independently label media as real or fake.

Fine-tuning is technically feasible because the existing artifact is a trainable image-classification model and its repository exposes training checkpoints. It is **not justified with the data currently established**: there is no leakage-safe training/validation split, no original DFDC video corpus or metadata, uncertain overlap between the model's training data and these benchmarks, and no untouched independent test cohort for a future decision. The local M4/MPS environment is adequate to prototype a small training run, but has no CUDA GPU and has not been profiled for full fine-tuning.

Two research candidates are worth a controlled evaluation later: FTCN for temporal video cues, and the smaller MS-EffGCViT B0 face detector for a frame-based comparison. Neither should be selected from published/model-card metrics alone. In particular, the DeepfakeBench implementation is non-commercially licensed, and the MS-EffGCViT repository is gated and requires remote custom code.

## Scope and evidence checked

This report uses the existing artifacts and does not change weights, thresholds, inference code, or evaluation outputs:

- [Celeb-DF full-frame results](../results/celeb-df-v2/celeb_df_fulltest_exp_a_fullframe.json)
- [Celeb-DF MTCNN results](../results/celeb-df-v2/celeb_df_fulltest_exp_b_mtcnn.json)
- [Celeb-DF comparison](../results/celeb-df-v2/celeb_df_fulltest_comparison_report.md)
- [Media diagnostic report](../results/celeb-df-v2/media_diagnostic_report.md)
- [Threshold calibration report](../results/celeb-df-v2/threshold-calibration/threshold_calibration_report.md)
- [Threshold validation scores](../results/celeb-df-v2/threshold-calibration/threshold_validation_scores.json) and [threshold sweep](../results/celeb-df-v2/threshold-calibration/threshold_sweep.csv)
- [DFDC evaluation report](../results/dfdc/dfdc_evaluation_report.md)
- [DFDC evaluation JSON](../results/dfdc/dfdc_evaluation.json), [sample manifest](../results/dfdc/dfdc_manifest.csv), [metric summary](../results/dfdc/dfdc_metric_summary.csv), [confusion matrix](../results/dfdc/dfdc_confusion_matrix.csv), and saved [ROC](../results/dfdc/dfdc_roc_curve_data.csv) / [precision-recall](../results/dfdc/dfdc_precision_recall_curve_data.csv) data

I recomputed Celeb-DF accuracy, precision, recall, F1, ROC-AUC, and confusion matrices from the per-video labels and fake scores; they match both baseline JSON summaries. I recomputed DFDC ROC-AUC from its per-video scores; it matches the JSON and metric CSV. The DFDC confusion counts also match the JSON/CSV.

**Artifact caveat:** the DFDC top-level `face_audit` and report give 1,018 detections spanning the full frame, 11 true no-face fallbacks, 170 effective crops, and 80 groups with no effective crop. However, `dfdc_evaluation.json`'s MTCNN threshold record and `dfdc_metric_summary.csv` still say `face_fallback_frames: 1029`. That stale field appears to combine the 1,018 full-frame-sized detections with the 11 no-face fallbacks. The separate counters and core performance metrics agree; do not interpret 1,029 as the number of true no-face fallbacks. Existing evaluation files were left unchanged.

## Existing model and score semantics

The Hugging Face model card describes `prithivMLmods/deepfake-detector-model-v1` as an **image classifier**, based on SigLIP, with `SiglipForImageClassification` architecture and class 0=`fake`, class 1=`real`. The current Hub API metadata identifies the base as `google/siglip2-base-patch16-512`, lists `prithivMLmods/OpenDeepfake-Preview` as its dataset, and tags the model Apache-2.0. The card's prose and the API's base-model metadata are not fully consistent, so a future experiment should pin and inspect an exact revision. The API lists about 92.9M parameters and a 371.6 MB F32 weight file.

For the saved evaluations:

- The positive class is **fake**, class index 0.
- Frame scores are softmax outputs over classification logits. They are not logits.
- The saved video/group fake score is the arithmetic mean of sampled frame-level fake scores (8 frames per Celeb-DF video; 8 available frames per DFDC group).
- These softmax scores are **not demonstrated to be calibrated probabilities**. No saved calibration curve, Brier score, or expected calibration error establishes probabilistic reliability.
- This is framewise image inference followed by mean pooling, not a model that learns temporal video consistency. A mean of frame scores does not establish temporal reasoning.

The model card reports a 94.44% image-level accuracy on 19,999 samples. That is a model-author result, not an independently verified video benchmark: the card does not supply enough information about sample provenance, split construction, identity/source separation, or training-data composition to assess leakage or compare it to these video results. Hub metadata names OpenDeepfake-Preview, but does not establish whether Celeb-DF, DFDC, or overlapping source material was present. Training-set overlap is unknown.

## Celeb-DF v2 findings

The official test cohort contains 518 videos: 178 real and 340 fake. Both configurations used the same videos, labels, 8-frame sampling limit, mean aggregation, model, and fixed 0.5 threshold.

| Metric at threshold 0.5 | Full-frame | MTCNN crop |
| --- | ---: | ---: |
| Accuracy | 0.6680 | 0.6776 |
| Precision | 0.6641 | 0.6868 |
| Fake recall / sensitivity | 1.0000 | 0.9353 |
| Specificity | 0.0337 | 0.1854 |
| False-positive rate | 0.9663 | 0.8146 |
| False-negative rate | 0.0000 | 0.0647 |
| F1 | 0.7981 | 0.7920 |
| Balanced accuracy | 0.5169 | 0.5603 |
| ROC-AUC | 0.5192 | 0.6664 |
| Confusion matrix (real/fake order) | `[[6, 172], [0, 340]]` | `[[33, 145], [22, 318]]` |

MTCNN reduced false positives by 27 (172 to 145), but introduced 22 false negatives. Its AUC and balanced accuracy are higher on this particular test cohort, while F1 is slightly lower. Neither arm has acceptable specificity at 0.5: full-frame incorrectly flags 172 of 178 real videos, and MTCNN flags 145 of 178.

The per-video score distributions also show weak separation. Median fake scores were 0.9346 for real and 0.9383 for fake full-frame; with MTCNN they were 0.7596 for real and 0.8426 for fake. These overlapping medians are descriptive, not calibration evidence.

### Crop reliability and frame-level errors

On Celeb-DF, MTCNN found faces in 4,141 of 4,144 sampled frames; 3 frames used full-frame fallbacks. This suggests high detection availability for this cohort, not uniformly useful crops. The diagnostic report found smaller median crops and greater crop-area variation among MTCNN-missed fakes. Most full-frame false positives remained false positives after removing their highest-scoring frame; most MTCNN false negatives remained negative after removing their lowest-scoring frame. Errors therefore were generally not explained by a single outlier frame.

## Threshold-development evidence

The separate threshold cohort contains 75 non-test Celeb-DF videos (30 real, 45 fake) from identity groups 59, 60, and 61. Its manifest had zero exact test-path overlap and zero identity-token overlap with the official test list. It is a small same-dataset, three-group development cohort, not a broad independent validation.

The existing sweep covers 0.10–0.90 in increments of 0.01. Its ROC-AUC / average precision were 0.5915 / 0.6428 full-frame and 0.5756 / 0.6320 MTCNN. At 0.5, full-frame recall was 1.000 with FPR 0.967; MTCNN recall was only 0.178 with FPR 0.167. Under the report's provisional 95% minimum-recall rule:

- Full-frame has a **development-only candidate** at 0.74: recall 0.9556 (43/45), specificity 0.2000 (6/30), FPR 0.8000 (24/30), accuracy 0.6533, balanced accuracy 0.5778.
- MTCNN has no grid threshold meeting the 95% recall floor. Its maximum recall is 0.9111 at thresholds 0.10–0.13; even at 0.13, FPR is 0.8000.

The threshold report explicitly labels 0.74 provisional. It does not make it a production threshold. It would still falsely flag 80% of real videos in that development cohort. Threshold results also reverse the test-set AUC ordering, warning that configuration rankings are unstable across these small cohorts. The official test scores were not used in the threshold sweep.

## DFDC evidence and limitations

The available DFDC directory did **not** contain original videos or metadata. It contained 128x128 PNG frame groups arranged under `real/` and `fake/`. The deterministic evaluation used all 76 real groups and 76 of 305 fake groups (seed 20261230). The manifest records the evaluated groups, but the source-video identity, real/fake pairing, manipulation method, original duration, and original resolution could not be verified. This is a limited frame-group proxy experiment, not an original-video DFDC benchmark.

At threshold 0.5:

| Metric | Full-frame | MTCNN |
| --- | ---: | ---: |
| Accuracy / balanced accuracy | 0.5000 / 0.5000 | 0.5000 / 0.5000 |
| Precision / recall | 0.0000 / 0.0000 | 0.0000 / 0.0000 |
| Specificity / FPR | 1.0000 / 0.0000 | 1.0000 / 0.0000 |
| FNR / F1 | 1.0000 / 0.0000 | 1.0000 / 0.0000 |
| ROC-AUC | 0.4671 | 0.4797 |
| Confusion matrix (real/fake order) | `[[76, 0], [76, 0]]` | `[[76, 0], [76, 0]]` |

Both arms classified every group as real; full-frame at 0.74 did the same. All fake-group scores were below 0.5. The median fake score was 0.0684 full-frame and 0.0707 MTCNN, versus 0.0902 and 0.0887 for real groups. The below-chance AUCs suggest poor ranking on this proxy sample, but cannot establish performance on source videos because frame-group composition and preprocessing may drive the result.

The DFDC crop audit is also concerning: only 170 of 1,199 sampled frames had effective face crops; 1,018 detections covered the entire frame; 11 frames had no face detection; 80 of 152 groups had no effective crop. Consequently, the purported crop arm often did not isolate a face. Results cannot establish that a consistent MTCNN crop strategy improves or harms DFDC video detection.

## Generalization and suitability assessment

| Question | Assessment from current evidence |
| --- | --- |
| Does it distinguish authentic from manipulated videos? | Not reliably established. Full-frame Celeb-DF AUC 0.519 is near chance. MTCNN AUC 0.666 shows some ranking signal on that cohort, but fixed-threshold false alarms remain extreme. DFDC proxy AUCs are below chance and recall is zero. |
| Is false-positive performance acceptable? | No. At 0.5, Celeb-DF FPR is 0.966 full-frame and 0.815 MTCNN. The small development cohort also has 0.8 FPR at the provisional full-frame 0.74 candidate. |
| Does it retain fake recall? | Only with substantial false-positive cost on Celeb-DF. Full-frame recall is 1.0 at 0.5; MTCNN is 0.935. On the DFDC frame-group sample both are 0. |
| Does it generalize across datasets? | Not demonstrated. The available DFDC proxy is not equivalent to source-video evaluation, and its scores do not support a claim of generalization. The Celeb-DF threshold cohort is small and same-domain. |
| Does face cropping consistently help? | No. MTCNN improves Celeb-DF test AUC/specificity but lowers recall; the small calibration cohort has lower MTCNN AUC and very poor recall at 0.5; the DFDC crop audit indicates that most frames were not effectively cropped. |
| Are scores interpretable/calibrated? | The class mapping and softmax operation are known, but softmax values are not calibrated probabilities. The model provides no demonstrated causal explanation for its decisions; frame scores and crop audit provide diagnostics, not explanations. |
| Is performance established on unfamiliar identities/manipulations? | No. The calibration data cover only three identity groups; the DFDC proxy has no verified source identities or manipulation labels. Model training-data exposure and manipulation coverage are unknown. |

The Celeb-DF cohort is fake-heavy (340/518), while the DFDC proxy sample is balanced. Accuracy and precision will therefore change with prevalence and should not be used alone for cross-dataset claims. ROC-AUC is prevalence-independent but remains sensitive to the evaluated sample and its acquisition/preprocessing. Neither dataset licenses a claim about real-world authenticity detection generally.

## Retain, fine-tune, or replace

### Option A — retain experimentally (recommended)

Keep the current model available for research and controlled comparison, but label its result inconclusive/experimental. Any eventual user-facing use should treat it as a non-decisive signal, communicate uncertainty, and require corroboration or human review. Do not translate its raw score into a trust, fraud, or authenticity decision.

This option preserves the investment in the existing pipeline without overstating its evidence. It does not endorse the current threshold or face-crop mode.

### Option B — fine-tune the current model (not yet justified)

**Technical feasibility:** The model is a trainable `SiglipForImageClassification`; its Hub repository lists checkpoint, optimizer, scheduler, and training-state files. The training state records two epochs and a 32-sample batch. Thus fine-tuning is technically possible without changing the current production weights. The current local machine reports an Apple M4, 16 GB unified memory, PyTorch MPS available, and no CUDA GPU. This is enough to attempt a small pilot, but not proof of acceptable full-fine-tuning throughput or memory use.

**Data readiness is the blocker.** The local Celeb-DF v2 tree contains 590 `Celeb-real`, 5,639 `Celeb-synthesis`, and 300 `YouTube-real` videos, but the only split file found is `List_of_testing_videos.txt`. A leakage-safe training/validation split has not been established. The three non-test identity groups used for threshold development must not be reused as training data. Reusing other clips from identities/sources represented in the historical test set could leak identity or source cues. The historical 518-video test has already been examined and must remain a historical result, not become training, threshold-selection, or model-selection data.

The DFDC material is not suitable for supervised video fine-tuning: source videos and metadata are absent, identities/pairs are unknown, and the sample is small. In addition, the current model's own training-data composition is insufficiently documented to rule out benchmark overlap.

Fine-tuning should be reconsidered only after acquiring a sufficiently large labeled **original-video** training corpus, constructing source/identity-disjoint train and validation partitions, retaining an untouched new test cohort, and documenting dataset/model licensing. A leakage audit and baseline candidate comparison should precede any training run.

### Option C — replace after independent bake-off (not yet justified)

The current detector is weak enough to justify evaluating alternatives, but not enough to select one without a same-pipeline comparison. Published or model-card scores use different datasets, splits, frame policies, crop pipelines, and aggregation; they cannot be compared directly with the NiveshaQ results.

| Candidate | Architecture / training evidence | License and practical requirements | Fit and limitations |
| --- | --- | --- | --- |
| **FTCN + Temporal Transformer** ([paper](https://arxiv.org/abs/2108.06693); implementation in [DeepfakeBench](https://github.com/SCLBD/DeepfakeBench)) | 3D ResNet-derived fully temporal convolution restricts spatial kernels while modeling temporal cues; a temporal transformer handles longer-range consistency. The paper trains on FaceForensics++ (whose standard manipulations include DeepFakes, Face2Face, FaceSwap, and NeuralTextures) and reports experiments on unseen forgeries/perturbations. DeepfakeBench includes FTCN among its video detectors and supplies pretrained detector weights. | DeepfakeBench's repository is CC BY-NC 4.0; individual code, checkpoint, and dataset terms still require review. It is a clip/video pipeline with face preprocessing and temporal inputs, so expect more decode/preprocessing work and profile GPU/MPS requirements. | Best conceptual fit for temporal video evidence and an informative research candidate. Its paper results are not a guarantee on NiveshaQ's target domain; some fakes may have coherent temporal artifacts, and the benchmark's published frame-level results are not directly comparable to our video-level 8-frame mean. Non-commercial repository terms may preclude commercial integration without separate permission. |
| **MS-EffGCViT B0 (DeepGuard)** ([model card](https://huggingface.co/KoreaPeter/ms-eff-gcvit-deepfake-b0-ff-plus-plus)) | EfficientNet-B0-style convolutional patch embedding with local/global context vision-transformer blocks and multi-scale features. The card identifies FF++ training but does not state the exact method partition; the standard FF++ set includes DeepFakes, Face2Face, FaceSwap, and NeuralTextures. Its video pipeline samples frames, detects/crops faces, and aggregates frame scores. The card reports Celeb-DF-v2 cross-dataset AUC 0.6999 / accuracy 0.7259 for B0; these are author-reported. | Hub metadata tags the model MIT, but the model is gated and its examples require `trust_remote_code=True`; review access terms, code, checkpoint provenance, and dataset restrictions before use. About 8.9M parameters / 0.85 GFLOPs at 224px according to its card; no comparable NiveshaQ-device runtime has been measured. | Practical frame-level challenger with a documented video wrapper and modest stated size. It still does not learn long-range temporal consistency, and its card results are not independent validation. Its preprocessing differs from the existing MTCNN pipeline, so test under a controlled, fixed protocol. |
| **Effort (CLIP-L/14 + Effort)** ([official repository](https://github.com/YZY-stack/Effort-AIGI-Detection)) | Orthogonal-subspace method using a CLIP-L/14 image encoder; authors release a checkpoint trained on FaceForensics++ face forgeries (the standard set includes DeepFakes, Face2Face, FaceSwap, and NeuralTextures). Inference is per face image/frame, not a temporal-video model. | Repository is CC BY-NC 4.0. The authors' table reports about 303M parameters and 155.9 GFLOPs, making it a substantially heavier candidate; face extraction and GPU profiling are needed. | Possible research comparator for frame-level forgery cues, but poor first deployment choice given compute and licensing, and video scores would still require external aggregation. |

DeepfakeBench is a useful *evaluation framework*, not a single model: its repository describes 36 detectors, including video methods, and datasets spanning FF++, Celeb-DF, and DFDC. It also standardizes face preprocessing and supports cross-dataset evaluation. Its published table is explicitly based on frame-level AUC and its repository is non-commercially licensed, so it should be treated as a research reference unless separate commercial rights are established.

An image-only synthetic-image detector such as [CommunityForensics DeepfakeDet-ViT](https://huggingface.co/buildborderless/CommunityForensics-DeepfakeDet-ViT) is not a direct replacement for face-manipulated video detection, even though its Hub metadata tags it MIT. It should not be selected based on image-generation claims for this video task.

## Remaining risks and limitations

1. **No reliable threshold:** 0.5 yields unacceptable Celeb-DF false alarms; the 0.74 point is development-only, based on 75 videos and still has 80% FPR. No production threshold is recommended.
2. **Dataset/training leakage is unknown:** the model card names OpenDeepfake-Preview but does not document enough composition or split detail to establish independence from Celeb-DF/DFDC.
3. **The DFDC evaluation is a proxy:** no source videos, metadata, identity grouping, or manipulation pairing were available. It cannot answer whether the detector works on original DFDC videos.
4. **Crop behavior is domain-sensitive:** MTCNN is reliable on sampled Celeb-DF frames but often failed to isolate faces on 128x128 DFDC frames. The existing DFDC crop-fallback count also has a stale aggregate field.
5. **Score calibration is unknown:** softmax outputs are treated as ranking scores, not calibrated confidence. No calibration or uncertainty bounds are present.
6. **Small validation cohort:** three identity groups and 75 videos are inadequate for stable threshold or model selection. No confidence intervals are reported.
7. **Threshold and model-selection reuse:** the historical test was used for baseline evaluation and has been inspected in this report. Future tuning/model selection should use new development data and a fresh sealed test set rather than adapt to the 518-video test.
8. **Dataset and candidate licensing:** dataset access/use conditions are distinct from code/model licenses. Review rights for training, derived crops, model checkpoints, and commercial use before acquiring data or integrating alternatives.
9. **Scope of claim:** these face-forgery datasets do not establish performance on non-face manipulation, fully generated video, audio/video synchronization attacks, or arbitrary internet media.

## Recommended next steps

1. Obtain the original DFDC videos and official metadata under the dataset's access terms. Build a manifest with verified labels, source/identity relationships, manipulation method, duration, resolution, and missing/corrupt-file status.
2. Set aside a new, sealed, source/identity-disjoint test cohort that has not been used for baseline review, threshold selection, fine-tuning, or candidate choice. Keep the existing Celeb-DF metrics as historical evidence only.
3. Establish labeled original-video train/development partitions with source/identity grouping. Document model-training overlap uncertainty and dataset permissions before using any clips.
4. Run a same-video bake-off of current full-frame, a corrected/reliable face-crop pipeline, FTCN, and (if code/terms pass review) MS-EffGCViT B0. Hold sampling, labels, video aggregation, failure accounting, and evaluation cohort constant; tune thresholds only on development data.
5. Report class-specific error counts, specificity/FPR and fake recall, ROC/PR, calibration metrics, confidence intervals, subgroup/domain results, crop quality, and per-video failures. Choose an operating point from explicit product costs on development data; evaluate it once on the sealed test.
6. Only after these gates should the team decide whether to fine-tune or replace. Until then, keep the current detector experimental and non-decisive; do not alter production inference or thresholds as part of this report.

## References

- Current model card and files: [prithivMLmods/deepfake-detector-model-v1](https://huggingface.co/prithivMLmods/deepfake-detector-model-v1); [Hub API metadata](https://huggingface.co/api/models/prithivMLmods/deepfake-detector-model-v1).
- DeepfakeBench framework, datasets, preprocessing, checkpoints, results, and license: [GitHub repository](https://github.com/SCLBD/DeepfakeBench); [DeepfakeBench paper](https://arxiv.org/abs/2307.01426).
- FTCN: Zheng et al., [Exploring Temporal Coherence for More General Video Face Forgery Detection](https://arxiv.org/abs/2108.06693), ICCV 2021.
- MS-EffGCViT candidate: [Hugging Face model card](https://huggingface.co/KoreaPeter/ms-eff-gcvit-deepfake-b0-ff-plus-plus); [DeepGuard implementation](https://github.com/HanMoonSub/DeepGuard).
- Effort candidate and licensing: [official repository](https://github.com/YZY-stack/Effort-AIGI-Detection); [paper](https://arxiv.org/abs/2411.15633).
