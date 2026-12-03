"""Rank v1.0.0 candidates and reproduce the reviewed healthcare sample."""
import argparse
import csv
import hashlib
from collections import Counter
from pathlib import Path

YEARS = range(2020, 2024)
RANK_FIELDS = ["year", "rank", "uuid", "victim", "incident-date", "sha256", "sources"]
REVIEW_FIELDS = ["decision", "source_url", "evidence"]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def rank_candidates(path):
    if hashlib.md5(path.read_bytes()).hexdigest() != "0937ce926fae9da1b901ebb8f8b27c3c":
        raise ValueError("Expected incidents.csv from Zenodo release 1.0.0")
    candidates = []
    for row in read_csv(path):
        year = row["incident-date"][:4]
        if row["sector"] == "Healthcare" and year in {"2020", "2021", "2022", "2023"}:
            row["year"] = int(year)
            row["sha256"] = hashlib.sha256(row["uuid"].encode("utf-8")).hexdigest()
            candidates.append(row)
    counts = Counter()
    candidates.sort(key=lambda row: (row["year"], row["sha256"]))
    for row in candidates:
        counts[row["year"]] += 1
        row["rank"] = counts[row["year"]]
    return candidates


def apply_review(candidates, decisions):
    by_uuid = {row["uuid"]: row for row in decisions}
    if len(by_uuid) != len(decisions):
        raise ValueError("Repeated UUID in review")
    selected, excluded = [], []
    counts = Counter()
    for row in candidates:
        year = row["year"]
        if counts[year] == 6:
            continue
        review = by_uuid.pop(row["uuid"], None)
        if not review or not review["source_url"].strip() or not review["evidence"].strip():
            raise ValueError(f"Review required for {year} rank {row['rank']} ({row['victim']})")
        entry = {**row, **{field: review[field] for field in REVIEW_FIELDS}}
        if entry["decision"] == "include":
            selected.append(entry)
            counts[year] += 1
        elif entry["decision"] == "exclude":
            excluded.append(entry)
        else:
            raise ValueError(f"Invalid decision for {row['uuid']}")
    if by_uuid or any(counts[year] != 6 for year in YEARS):
        raise ValueError("Review must cover the ranked prefix through six eligible cases per year")
    return selected, excluded


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incidents", type=Path)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    candidates = rank_candidates(args.incidents)
    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / "ranked_candidates.csv", RANK_FIELDS, candidates)
    print(f"Ranked {len(candidates)} candidates")
    if args.review:
        selected, excluded = apply_review(candidates, read_csv(args.review))
        fields = RANK_FIELDS[:-1] + REVIEW_FIELDS
        write_csv(args.out / "selected_incidents.csv", fields, selected)
        write_csv(args.out / "exclusion_log.csv", fields, excluded)
        print(f"Selected {len(selected)} incidents and logged {len(excluded)} exclusions")


if __name__ == "__main__":
    main()
