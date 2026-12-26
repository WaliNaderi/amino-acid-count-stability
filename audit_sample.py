"""Create a human-audit sheet from all 106 drug labels in data_manifest.csv.

Exports every record with its AI second-reading decision so an independent
human reader can verify each one manually in a browser or PDF viewer.

Output columns:
  drug_id, drug_name, site, source_url, local_filename,
  ai_reading, ai_integer, human_verified_reading, is_correct, notes

Usage:
    python audit_sample.py [--seed N] [--size 106]

The resulting human_audit_sheet.csv can be filled in manually and compared
against the AI readings to document independent human adjudication.
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

MANIFEST = Path("data_manifest.csv")
READINGS = Path("second_reading") / "readings.csv"
OUTPUT = Path("human_audit_sheet.csv")


def load_manifest(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_readings(path: Path) -> dict[str, dict]:
    readings: dict[str, dict] = {}
    if not path.exists():
        return readings
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            readings[row["ID"]] = row
    return readings


def stratified_sample(rows: list[dict], size: int, seed: int | None = None) -> list[dict]:
    """Return a stratified sample across CA and AU sites."""
    rng = random.Random(seed)
    ca = [r for r in rows if r["site"] == "CA"]
    au = [r for r in rows if r["site"] == "AU"]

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
            [
                "drug_id",
                "drug_name",
                "site",
                "source_url",
                "local_filename",
                "ai_reading",
                "ai_integer",
                "human_verified_reading",
                "is_correct",
                "notes",
            ]
        )
        for r in rows:
            writer.writerow(
                [
                    r["drug_id"],
                    r["drug_name"],
                    r.get("site", ""),
                    r.get("source_url", ""),
                    f"{r['drug_id']}.pdf",
                    r.get("ai_reading", ""),
                    r.get("ai_integer", ""),
                    "",  # human_verified_reading - fill in manually
                    "",  # is_correct - fill in manually
                    "",  # notes - fill in manually
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Create human-audit sheet")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument(
        "--size", type=int, default=106, help="Sample size (106 = all records)"
    )
    args = parser.parse_args()

    if not MANIFEST.exists():
        print(f"ERROR: {MANIFEST} not found")
        return

    manifest = load_manifest(MANIFEST)
    readings = load_readings(READINGS)

    # Attach AI reading info from second_reading/readings.csv
    for row in manifest:
        rid = row["drug_id"]
        if rid in readings:
            row["ai_reading"] = readings[rid]["Decision"]
            row["ai_integer"] = readings[rid]["Integer"]
        else:
            row["ai_reading"] = ""
            row["ai_integer"] = ""

    if args.size >= len(manifest):
        sample = manifest
        print(f"Using all {len(manifest)} records (--size >= total rows).")
    else:
        sample = stratified_sample(manifest, args.size, args.seed)
        print(f"Using stratified sample of {len(sample)} records.")

    write_sheet(sample, OUTPUT)

    ca_n = sum(1 for r in sample if r.get("site") == "CA")
    au_n = sum(1 for r in sample if r.get("site") == "AU")
    print(f"Wrote {len(sample)} rows to {OUTPUT}")
    print(f"  CA rows: {ca_n}, AU rows: {au_n}")
    print("\nFill in human_verified_reading, is_correct, and notes columns manually.")
    print("source_url values let you open blocked AU PDFs directly in your browser.")


if __name__ == "__main__":
    main()
