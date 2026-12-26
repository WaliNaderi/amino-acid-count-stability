"""Create a stratified human-audit sample from second_reading/readings.csv.

Randomly selects 20-30 rows across CA and AU sites from the second-reading
results and exports them to human_audit_sheet.csv for independent human
verification.

Output columns:
  drug_id, drug_name, local_filename, ai_reading, ai_integer,
  human_verified_reading, is_correct, notes

Usage:
    python audit_sample.py [--seed N] [--size 25]

The resulting human_audit_sheet.csv can be filled in manually and compared
against the AI readings to document independent human adjudication.
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

READINGS = Path("second_reading") / "readings.csv"
OUTPUT = Path("human_audit_sheet.csv")

DECISION_MAP = {
    "NUMBER": "NUMBER",
    "ABSTAIN": "ABSTAIN",
    "UNRESOLVED": "UNRESOLVED",
}


def load_readings(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def stratified_sample(rows: list[dict], size: int, seed: int | None = None) -> list[dict]:
    """Return a stratified sample across CA and AU sites."""
    rng = random.Random(seed)
    ca = [r for r in rows if r["ID"].startswith("CA") or r["ID"][0].isdigit()]
    au = [r for r in rows if r["ID"].startswith("AU")]

    # Allocate proportionally, with at least 5 from each site
    ca_n = max(5, round(size * len(ca) / len(rows)))
    au_n = max(5, round(size * len(au) / len(rows)))
    # Adjust to hit the target size
    while ca_n + au_n > size:
        if ca_n > au_n:
            ca_n -= 1
        else:
            au_n -= 1
    while ca_n + au_n < size:
        ca_n += 1

    sampled = rng.sample(ca, min(ca_n, len(ca))) + rng.sample(au, min(au_n, len(au)))
    rng.shuffle(sampled)
    return sampled


def write_sheet(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(
            ["drug_id", "drug_name", "local_filename", "ai_reading", "ai_integer",
             "human_verified_reading", "is_correct", "notes"]
        )
        for r in rows:
            writer.writerow(
                [
                    r["ID"],
                    r["Molecule"],
                    f"{r['ID']}.pdf",
                    r["Decision"],
                    r["Integer"],
                    "",  # human_verified_reading - fill in manually
                    "",  # is_correct - fill in manually
                    "",  # notes - fill in manually
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Create human-audit sample sheet")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--size", type=int, default=25, help="Sample size")
    args = parser.parse_args()

    if not READINGS.exists():
        print(f"ERROR: {READINGS} not found")
        return

    rows = load_readings(READINGS)
    sample = stratified_sample(rows, args.size, args.seed)
    write_sheet(sample, OUTPUT)

    ca_n = sum(1 for r in sample if not r["ID"].startswith("AU"))
    au_n = sum(1 for r in sample if r["ID"].startswith("AU"))
    print(f"Wrote {len(sample)} rows to {OUTPUT}")
    print(f"  CA rows: {ca_n}, AU rows: {au_n}")
    print("\nFill in human_verified_reading, is_correct, and notes columns manually.")


if __name__ == "__main__":
    main()
