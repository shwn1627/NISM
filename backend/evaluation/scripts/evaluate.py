import csv
import time
from pathlib import Path

from modules.investment import analyze_text
from modules.platform_check import analyze_platform

CASES_PATH = Path(__file__).resolve().parents[1] / "data" / "rule-based" / "cases.csv"


def flagged(text, url):
    """A promotion is flagged if the claims check or the link check shows suspicious indicators."""
    inv = analyze_text(text)
    plat = analyze_platform(url, "")
    return inv["status"] == "suspicious" or plat["status"] == "suspicious_indicators"


def main():
    tp = fp = fn = tn = 0
    times = []
    print(f"{'ID':<5}{'Truth':<8}{'Flagged':<9}Result")
    with CASES_PATH.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            truth = int(row["label"])
            start = time.perf_counter()
            pred = int(flagged(row["text"], row["url"]))
            times.append((time.perf_counter() - start) * 1000)

            if truth and pred:
                tp, outcome = tp + 1, "caught"
            elif truth and not pred:
                fn, outcome = fn + 1, "MISSED scam"
            elif not truth and pred:
                fp, outcome = fp + 1, "FALSE ALARM"
            else:
                tn, outcome = tn + 1, "correct"
            print(f"{row['id']:<5}{truth:<8}{pred:<9}{outcome}")

    def ratio(a, b):
        return a / b if b else 0.0

    precision, recall = ratio(tp, tp + fp), ratio(tp, tp + fn)
    f1 = ratio(2 * precision * recall, precision + recall)
    print("\nConfusion matrix")
    print(f"  scam caught (TP) {tp:>3}    scam missed (FN) {fn:>3}")
    print(f"  false alarm (FP) {fp:>3}    honest passed (TN) {tn:>3}")
    print(f"\nPrecision {precision:.2f}   Recall {recall:.2f}   F1 {f1:.2f}")
    print(f"False-positive rate {ratio(fp, fp + tn):.2f}   False-negative rate {ratio(fn, fn + tp):.2f}")
    print(f"Average time {sum(times) / len(times):.2f} ms per case ({len(times)} cases)")


if __name__ == "__main__":
    main()