"""Evaluate a completed human-audit sheet and publish summary metrics.

Reads human_audit_sheet.csv and calculates publication-ready statistics:
  - Overall accuracy (%)
  - Precision, recall, F1 (treating NUMBER as positive, ABSTAIN/UNRESOLVED as negative)
  - Counts of verified vs. discrepant cases
  - 95% Wilson score confidence intervals (via scipy.stats.proportion_confint)

Outputs audit_summary.txt with a clean, manuscript-ready summary.

Usage:
    python evaluate_audit.py [--sheet human_audit_sheet.csv]
"""

from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path

from scipy.stats import proportion_confint

SHEET = Path("human_audit_sheet.csv")
OUTPUT = Path("audit_summary.txt")

# Decision classes considered "positive" for precision/recall/F1
POSITIVE_DECISIONS = {"NUMBER"}


def load_sheet(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wilson_ci(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n."""
    if n == 0:
        return (0.0, 0.0)
    low, high = proportion_confint(k, n, alpha=alpha, method="wilson")
    return (float(low), float(high))


def evaluate(rows: list[dict]) -> dict:
    """Compute evaluation metrics from completed audit rows."""
    total = 0
    correct = 0
    tp = fp = fn = tn = 0

    site_stats: dict[str, dict] = {}

    for row in rows:
        ai = (row.get("ai_reading") or "").strip().upper()
        human = (row.get("human_verified_reading") or "").strip().upper()
        site = (row.get("site") or "").strip()

        if not human:
            # Row not yet filled in by human reader; skip from metrics
            continue

        total += 1
        is_correct = (row.get("is_correct") or "").strip().lower() in {"1", "true", "yes", "y"}
        # If is_correct blank, derive from agreement
        if not row.get("is_correct"):
            is_correct = ai == human

        if is_correct:
            correct += 1

        # Per-site tracking
        if site not in site_stats:
            site_stats[site] = {"total": 0, "correct": 0}
        site_stats[site]["total"] += 1
        if is_correct:
            site_stats[site]["correct"] += 1

        ai_pos = ai in POSITIVE_DECISIONS
        human_pos = human in POSITIVE_DECISIONS

        if ai_pos and human_pos:
            tp += 1
        elif ai_pos and not human_pos:
            fp += 1
        elif not ai_pos and human_pos:
            fn += 1
        else:
            tn += 1

    accuracy = correct / total if total else 0.0
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0

    acc_ci = wilson_ci(correct, total)
    prec_ci = wilson_ci(tp, tp + fp) if (tp + fp) else (0.0, 0.0)
    rec_ci = wilson_ci(tp, tp + fn) if (tp + fn) else (0.0, 0.0)
    f1_ci = wilson_ci(round(f1 * total), total) if total else (0.0, 0.0)

    return {
        "total": total,
        "correct": correct,
        "discrepant": total - correct,
        "accuracy": accuracy,
        "accuracy_ci": acc_ci,
        "precision": precision,
        "precision_ci": prec_ci,
        "recall": recall,
        "recall_ci": rec_ci,
        "f1": f1,
        "f1_ci": f1_ci,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "site_stats": site_stats,
    }


def format_pct(x: float) -> str:
    return f"{100 * x:.1f}%"


def format_ci(ci: tuple[float, float]) -> str:
    return f"[{100*ci[0]:.1f}%, {100*ci[1]:.1f}%]"


def write_summary(metrics: dict, path: Path) -> None:
    lines: list[str] = []
    lines.append("Human Audit Evaluation Summary")
    lines.append("=" * 45)
    lines.append("")
    lines.append(f"Total records evaluated: {metrics['total']}")
    lines.append(f"  Correctly verified:   {metrics['correct']}")
    lines.append(f"  Discrepant:           {metrics['discrepant']}")
    lines.append("")
    lines.append("Overall accuracy:")
    lines.append(f"  {format_pct(metrics['accuracy'])}  95% CI {format_ci(metrics['accuracy_ci'])}")
    lines.append("")
    lines.append("Binary classification (NUMBER = positive; ABSTAIN/UNRESOLVED = negative):")
    lines.append(f"  True positives (TP):  {metrics['tp']}")
    lines.append(f"  False positives (FP): {metrics['fp']}")
    lines.append(f"  False negatives (FN): {metrics['fn']}")
    lines.append(f"  True negatives (TN):  {metrics['tn']}")
    lines.append("")
    lines.append(f"  Precision: {format_pct(metrics['precision'])}  95% CI {format_ci(metrics['precision_ci'])}")
    lines.append(f"  Recall:    {format_pct(metrics['recall'])}  95% CI {format_ci(metrics['recall_ci'])}")
    lines.append(f"  F1-score:  {100*metrics['f1']:.1f}%  95% CI {format_ci(metrics['f1_ci'])}")
    lines.append("")
    lines.append("Per-site breakdown:")
    for site, stats in sorted(metrics["site_stats"].items()):
        acc = stats["correct"] / stats["total"] if stats["total"] else 0.0
        ci = wilson_ci(stats["correct"], stats["total"])
        lines.append(
            f"  {site}: {stats['correct']}/{stats['total']} = {format_pct(acc)}  "
            f"95% CI {format_ci(ci)}"
        )
    lines.append("")
    lines.append("Confidence intervals computed via Wilson score method (scipy.stats.proportion_confint).")
    lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate completed human-audit sheet")
    parser.add_argument(
        "--sheet", type=Path, default=SHEET, help="Path to human_audit_sheet.csv"
    )
    parser.add_argument(
        "--output", type=Path, default=OUTPUT, help="Path for audit_summary.txt"
    )
    args = parser.parse_args()

    if not args.sheet.exists():
        print(f"ERROR: {args.sheet} not found. Fill in human_audit_sheet.csv first.")
        return

    rows = load_sheet(args.sheet)
    filled = [r for r in rows if (r.get("human_verified_reading") or "").strip()]
    if not filled:
        print(f"ERROR: No human-verified rows found in {args.sheet}.")
        print("Fill in human_verified_reading (and optionally is_correct) for each row first.")
        return

    metrics = evaluate(filled)
    write_summary(metrics, args.output)
    print(f"Wrote {args.output}")
    print(f"  Evaluated {metrics['total']} verified rows.")
    print(f"  Accuracy: {format_pct(metrics['accuracy'])}  "
          f"95% CI {format_ci(metrics['accuracy_ci'])}")
    print(f"  Precision: {format_pct(metrics['precision'])}  "
          f"Recall: {format_pct(metrics['recall'])}  "
          f"F1: {100*metrics['f1']:.1f}%")


if __name__ == "__main__":
    main()
