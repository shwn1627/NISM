<<<<<<< HEAD
"""Evaluate the existing media model from a licensed, labelled CSV manifest."""

import argparse
import csv
import hashlib
import time
from collections import Counter, defaultdict
from pathlib import Path

from media_utils import IMAGE_EXT, VIDEO_EXT, extract_frames
from modules.media_model import FRAME_FLAG_THRESHOLD, MODEL_ID, _load, _score_frame

DEFAULT_THRESHOLD = FRAME_FLAG_THRESHOLD
REQUIRED_COLUMNS = {
    "sample_id", "path", "label", "group_id", "condition", "split", "source", "source_license",
}


def load_manifest(manifest_path):
    manifest_path = Path(manifest_path).resolve()
    with manifest_path.open(newline="", encoding="utf-8") as manifest_file:
        reader = csv.DictReader(manifest_file)
        if not reader.fieldnames or not REQUIRED_COLUMNS.issubset(reader.fieldnames):
            raise ValueError(f"Manifest must contain these columns: {', '.join(sorted(REQUIRED_COLUMNS))}")
        rows = list(reader)

    if not rows:
        raise ValueError("Manifest contains no media samples.")

    samples = []
    sample_ids, group_info, group_conditions = set(), {}, defaultdict(set)
    for row_number, row in enumerate(rows, start=2):
        sample_id = row["sample_id"].strip()
        group_id = row["group_id"].strip()
        label = row["label"].strip().lower()
        condition = row["condition"].strip()
        if condition.lower() == "original":
            condition = "original"
        split = row["split"].strip().lower()
        if not all((sample_id, group_id, condition, row["source"].strip(), row["source_license"].strip())):
            raise ValueError(f"Manifest row {row_number} has a missing required value.")
        if sample_id in sample_ids:
            raise ValueError(f"Duplicate sample_id on manifest row {row_number}: {sample_id}")
        if label not in ("real", "fake") or split not in ("development", "test"):
            raise ValueError(f"Invalid label or split on manifest row {row_number}.")
        sample_ids.add(sample_id)

        path = (manifest_path.parent / row["path"].strip()).resolve()
        if not path.is_file():
            raise ValueError(f"Media file does not exist on manifest row {row_number}: {path}")
        extension = path.suffix.lower()
        if extension not in IMAGE_EXT | VIDEO_EXT:
            raise ValueError(f"Unsupported media file on manifest row {row_number}: {path}")

        group_signature = (label, split)
        if group_id in group_info and group_info[group_id] != group_signature:
            raise ValueError(f"Original group {group_id} has conflicting labels or splits.")
        if condition in group_conditions[group_id]:
            raise ValueError(f"Duplicate condition {condition!r} in original group {group_id}.")
        group_info[group_id] = group_signature
        group_conditions[group_id].add(condition)
        samples.append({
            "sample_id": sample_id,
            "path": path,
            "label": label,
            "group_id": group_id,
            "condition": condition,
            "split": split,
            "source": row["source"].strip(),
            "source_license": row["source_license"].strip(),
            "extension": extension,
        })

    originals = {sample["group_id"]: sample for sample in samples if sample["condition"] == "original"}
    if len(originals) != sum(sample["condition"] == "original" for sample in samples):
        raise ValueError("Each original group must have exactly one original sample.")
    for sample in samples:
        original = originals.get(sample["group_id"])
        if original is None:
            raise ValueError(f"Sample {sample['sample_id']} has no matching original.")
        if (sample["label"], sample["split"]) != (original["label"], original["split"]):
            raise ValueError(f"Sample {sample['sample_id']} does not match its original label and split.")

    test_originals = [sample for sample in originals.values() if sample["split"] == "test"]
    counts = Counter(sample["label"] for sample in test_originals)
    if counts["real"] < 20 or counts["fake"] < 20:
        raise ValueError("Held-out test set needs at least 20 distinct original real and 20 distinct original fake samples.")
    original_hashes = {}
    for original in test_originals:
        if len(group_conditions[original["group_id"]]) < 2:
            raise ValueError(f"Test original {original['group_id']} has no compressed counterpart.")
    for original in originals.values():
        digest = _file_digest(original["path"])
        if digest in original_hashes:
            raise ValueError(
                f"Originals {original_hashes[digest]} and {original['group_id']} have identical file contents."
            )
        original_hashes[digest] = original["group_id"]
    return samples


def _file_digest(path):
    digest = hashlib.sha256()
    with path.open("rb") as media_file:
        for chunk in iter(lambda: media_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def score_samples(samples):
    processor, model, device, fake_index = _load()
    predictions = []
    for sample in samples:
        started = time.perf_counter()
        try:
            frames = extract_frames(str(sample["path"]), sample["extension"])
            if not frames:
                raise ValueError("No readable frames were extracted.")
            frame_scores = [
                _score_frame(frame, processor, model, device, fake_index)
                for _, frame in frames
            ]
            fake_score = sum(frame_scores) / len(frame_scores)
            predicted = "fake" if fake_score >= DEFAULT_THRESHOLD else "real"
            error = ""
        except Exception as err:
            fake_score = None
            predicted = ""
            error = f"{type(err).__name__}: {err}"
        predictions.append({
            **sample,
            "fake_score": fake_score,
            "predicted": predicted,
            "threshold": DEFAULT_THRESHOLD,
            "inference_ms": round((time.perf_counter() - started) * 1000, 3),
            "error": error,
        })
    return predictions


def compute_metrics(predictions):
    scored = [sample for sample in predictions if sample["error"] == ""]
    tp = sum(sample["label"] == "fake" and sample["predicted"] == "fake" for sample in scored)
    tn = sum(sample["label"] == "real" and sample["predicted"] == "real" for sample in scored)
    fp = sum(sample["label"] == "real" and sample["predicted"] == "fake" for sample in scored)
    fn = sum(sample["label"] == "fake" and sample["predicted"] == "real" for sample in scored)

    def ratio(numerator, denominator):
        return numerator / denominator if denominator else 0.0

    precision = ratio(tp, tp + fp)
    recall = ratio(tp, tp + fn)
    return {
        "samples": len(predictions),
        "scored": len(scored),
        "errors": len(predictions) - len(scored),
        "accuracy": ratio(tp + tn, len(scored)),
        "precision": precision,
        "recall": recall,
        "f1": ratio(2 * precision * recall, precision + recall),
        "false_positive_rate": ratio(fp, fp + tn),
        "confusion_matrix": {"tp": tp, "fp": fp, "fn": fn, "tn": tn},
        "average_inference_ms": (
            sum(sample["inference_ms"] for sample in scored) / len(scored) if scored else None
        ),
    }


def _write_predictions(path, predictions):
    columns = (
        "sample_id", "path", "label", "predicted", "fake_score", "threshold",
        "inference_ms", "extension", "condition", "group_id", "split",
        "source", "source_license", "error",
    )
    with path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=columns)
        writer.writeheader()
        for sample in predictions:
            writer.writerow({key: sample[key] for key in columns})


def _format_metrics(metrics):
    matrix = metrics["confusion_matrix"]
    average_time = metrics["average_inference_ms"]
    average_time_text = f"{average_time:.3f} ms/file" if average_time is not None else "n/a"
    return (
        f"- Samples: {metrics['samples']} ({metrics['scored']} scored, {metrics['errors']} errors)\n"
        f"- Accuracy / precision / recall / F1: "
        f"{metrics['accuracy']:.3f} / {metrics['precision']:.3f} / "
        f"{metrics['recall']:.3f} / {metrics['f1']:.3f}\n"
        f"- False-positive rate: {metrics['false_positive_rate']:.3f}\n"
        f"- Confusion matrix (TP / FP / FN / TN): "
        f"{matrix['tp']} / {matrix['fp']} / {matrix['fn']} / {matrix['tn']}\n"
        f"- Average inference time: {average_time_text}\n"
    )


def write_report(output_dir, predictions):
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_predictions(output_dir / "predictions.csv", predictions)
    test_rows = [sample for sample in predictions if sample["split"] == "test"]
    groups = {
        "Original": [sample for sample in test_rows if sample["condition"] == "original"],
        "Compressed": [sample for sample in test_rows if sample["condition"] != "original"],
        "Overall": test_rows,
    }
    report_lines = [
        "# Deepfake model evaluation",
        "",
        f"- Model: `{MODEL_ID}`",
        f"- Fake-score threshold: `{DEFAULT_THRESHOLD}` (fixed before held-out evaluation)",
        "- A file's score is the mean fake-class softmax score across extracted frames.",
        "- Compressed derivatives share their original's `group_id`; metrics count files, not independent source identities.",
        "- Raw scores are not calibrated probabilities.",
        "",
    ]
    for title, rows in groups.items():
        report_lines.extend([f"## {title} held-out test set", "", _format_metrics(compute_metrics(rows)), ""])
    report_lines.extend([
        "See `predictions.csv` for each file's label, score, threshold, type, compression condition, "
        "inference time, and any error.",
        "Inspect `source` and `source_license` in the manifest and confirm that all dataset terms permit this use.",
    ])
    report_path = output_dir / "report.md"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    return report_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", help="CSV manifest with labels, source/license, split, and compression grouping")
    parser.add_argument("--output-dir", default="media_evaluation", help="Directory for report and predictions")
    args = parser.parse_args()
    try:
        samples = load_manifest(args.manifest)
    except (OSError, ValueError) as err:
        parser.error(str(err))

    predictions = score_samples(samples)
    report_path = write_report(Path(args.output_dir), predictions)
    print(f"Evaluation report written to {report_path.resolve()}")
    print(f"Per-file predictions written to {(Path(args.output_dir) / 'predictions.csv').resolve()}")
=======
"""Evaluate prithivMLmods/deepfake-detector-model-v1 on Celeb-DF v2.

Reuses `extract_video_frames` from `media_utils.py` and `predict_frames_fake_prob`
from `modules/media_model.py`.

Usage:
    python evaluate_media.py --dataset-dir /path/to/Celeb-DF-v2 --max-frames 8 --limit 50
"""

import argparse
import json
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from media_utils import VIDEO_EXTENSIONS, extract_video_frames
from modules.media_model import MODEL_ID, predict_frames_fake_prob


def _infer_label_from_path(rel_path: str) -> int | None:
    """Return 1 for fake (synthesis), 0 for real, or None if unknown."""
    low = rel_path.lower()
    if "synthesis" in low or "fake" in low:
        return 1
    if "real" in low:
        return 0
    return None


def load_celeb_df_samples(dataset_dir: Path, limit: int | None = None) -> list[tuple[Path, int, str]]:
    """Load (video_path, y_true_fake, subset_name) pairs from Celeb-DF v2.

    y_true_fake: 1 = fake (Celeb-synthesis), 0 = real (Celeb-real / YouTube-real).
    Note: Celeb-DF v2's List_of_testing_videos.txt uses 1=real, 0=fake, so we
    normalize using directory names / inverted test-list convention.
    """
    samples: list[tuple[Path, int, str]] = []
    test_list = dataset_dir / "List_of_testing_videos.txt"

    if test_list.exists():
        for raw_line in test_list.read_text(encoding="utf-8", errors="ignore").splitlines():
            parts = raw_line.strip().split()
            if len(parts) < 2:
                continue
            raw_label_str, rel_path = parts[0], parts[1]
            video_path = dataset_dir / rel_path
            if not video_path.exists():
                continue

            inferred = _infer_label_from_path(rel_path)
            if inferred is not None:
                y_fake = inferred
            else:
                # Celeb-DF v2 official list convention: 1 = real, 0 = fake
                y_fake = 0 if raw_label_str == "1" else 1

            subset = Path(rel_path).parts[0] if Path(rel_path).parts else "unknown"
            samples.append((video_path, y_fake, subset))
    else:
        for video_path in sorted(dataset_dir.rglob("*")):
            if video_path.suffix.lower() not in VIDEO_EXTENSIONS:
                continue
            rel = str(video_path.relative_to(dataset_dir))
            inferred = _infer_label_from_path(rel)
            if inferred is None:
                continue
            subset = video_path.relative_to(dataset_dir).parts[0]
            samples.append((video_path, inferred, subset))

    if limit is not None and limit > 0:
        # Stratified slice when possible so both real and fake appear in --limit runs
        reals = [s for s in samples if s[1] == 0]
        fakes = [s for s in samples if s[1] == 1]
        half = limit // 2
        selected = reals[:half] + fakes[: (limit - min(len(reals), half))]
        if len(selected) < limit:
            remaining = [s for s in samples if s not in selected]
            selected.extend(remaining[: limit - len(selected)])
        return selected

    return samples


def evaluate(
    dataset_dir: Path,
    max_frames: int = 8,
    aggregation: str = "mean",
    threshold: float = 0.5,
    limit: int | None = None,
    output_path: Path | None = None,
) -> dict:
    samples = load_celeb_df_samples(dataset_dir, limit=limit)
    if not samples:
        raise SystemExit(
            f"No Celeb-DF v2 videos found in {dataset_dir}. "
            "Expected List_of_testing_videos.txt or Celeb-real/Celeb-synthesis/YouTube-real folders."
        )

    print(f"Model: {MODEL_ID}")
    print(f"Samples loaded: {len(samples)} (real={sum(1 for _, y, _ in samples if y == 0)}, fake={sum(1 for _, y, _ in samples if y == 1)})")
    print(f"Settings: max_frames={max_frames}, aggregation={aggregation}, threshold={threshold}")

    y_true: list[int] = []
    y_score: list[float] = []
    y_pred: list[int] = []
    per_video: list[dict] = []
    failures: list[dict] = []

    for idx, (video_path, label, subset) in enumerate(samples, start=1):
        try:
            frames = extract_video_frames(str(video_path), max_frames=max_frames)
            res = predict_frames_fake_prob(frames, aggregation=aggregation)
            fake_prob = float(res["fake_prob"])
            pred = 1 if fake_prob >= threshold else 0

            y_true.append(label)
            y_score.append(fake_prob)
            y_pred.append(pred)
            per_video.append(
                {
                    "video": str(video_path.relative_to(dataset_dir)),
                    "subset": subset,
                    "y_true_fake": label,
                    "fake_prob": fake_prob,
                    "y_pred_fake": pred,
                    "frames_sampled": len(frames),
                }
            )
        except Exception as exc:  # noqa: BLE001
            failures.append({"video": str(video_path), "error": str(exc)})

        if idx % 25 == 0 or idx == len(samples):
            print(f"Processed {idx}/{len(samples)} videos...")

    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, zero_division=0)
    rec = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist()
    auc = roc_auc_score(y_true, y_score) if len(set(y_true)) == 2 else None

    subset_stats = {}
    for subset_name in sorted({r["subset"] for r in per_video}):
        rows = [r for r in per_video if r["subset"] == subset_name]
        correct = sum(1 for r in rows if r["y_true_fake"] == r["y_pred_fake"])
        subset_stats[subset_name] = {
            "count": len(rows),
            "accuracy": round(correct / len(rows), 4),
            "mean_fake_prob": round(sum(r["fake_prob"] for r in rows) / len(rows), 4),
        }

    summary = {
        "model_id": MODEL_ID,
        "dataset_dir": str(dataset_dir),
        "evaluated": len(y_true),
        "failed": len(failures),
        "max_frames": max_frames,
        "aggregation": aggregation,
        "threshold": threshold,
        "metrics": {
            "accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1": round(float(f1), 4),
            "roc_auc": round(float(auc), 4) if auc is not None else None,
            "confusion_matrix_real0_fake1": cm,
        },
        "subset_breakdown": subset_stats,
        "failures": failures,
    }

    print("\n=== Celeb-DF v2 Evaluation Summary ===")
    print(json.dumps(summary, indent=2))

    if output_path:
        output_path.write_text(
            json.dumps({**summary, "videos": per_video}, indent=2),
            encoding="utf-8",
        )
        print(f"\nSaved detailed results to {output_path}")

    return summary


def main():
    parser = argparse.ArgumentParser(description="Evaluate NiveshaQ deepfake model on Celeb-DF v2.")
    parser.add_argument("--dataset-dir", type=Path, required=True, help="Path to Celeb-DF v2 root folder")
    parser.add_argument("--max-frames", type=int, default=8, help="Frames sampled per video (default: 8)")
    parser.add_argument(
        "--aggregation",
        choices=["mean", "max", "top_k"],
        default="mean",
        help="Frame-to-video probability aggregation (default: mean)",
    )
    parser.add_argument("--threshold", type=float, default=0.5, help="Fake probability threshold (default: 0.5)")
    parser.add_argument("--limit", type=int, default=None, help="Optional max videos for quick test runs")
    parser.add_argument("--output", type=Path, default=None, help="Optional JSON output path")
    args = parser.parse_args()

    evaluate(
        dataset_dir=args.dataset_dir,
        max_frames=args.max_frames,
        aggregation=args.aggregation,
        threshold=args.threshold,
        limit=args.limit,
        output_path=args.output,
    )
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)


if __name__ == "__main__":
    main()
