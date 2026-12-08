"""Score anonymised paper SUS forms; skip incomplete forms without imputation."""

import argparse
import csv
import json
import statistics
from pathlib import Path

ITEMS = [f"q{i}" for i in range(1, 11)]


def score(values):
    return 2.5 * sum(x - 1 if i % 2 == 0 else 5 - x for i, x in enumerate(values))


def summarise(path):
    codes, scores = set(), []
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = csv.DictReader(file)
        if rows.fieldnames != ["code", "role", *ITEMS]:
            raise ValueError("Use the column headings from responses.csv")
        for line, row in enumerate(rows, 2):
            code = (row["code"] or "").strip()
            if not code or code in codes or None in row or None in row.values():
                raise ValueError(f"Line {line}: check form code and column count")
            codes.add(code)
            answers = [row[item].strip() for item in ITEMS]
            if any(x and x not in ["1", "2", "3", "4", "5"] for x in answers):
                raise ValueError(f"Line {line}: use whole numbers 1 to 5 or a blank")
            if all(answers):
                scores.append(score(list(map(int, answers))))
    return {
        "forms": len(codes),
        "complete": len(scores),
        "incomplete": len(codes) - len(scores),
        "mean": statistics.mean(scores) if scores else None,
        "median": statistics.median(scores) if scores else None,
        "range": [min(scores), max(scores)] if scores else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    print(json.dumps(summarise(parser.parse_args().csv), indent=2))
