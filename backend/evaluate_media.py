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


if __name__ == "__main__":
    main()
