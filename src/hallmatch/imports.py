import csv
import io

from .engine import Applicant

COLUMNS = ("label", "id", "hall", "categories", "channel", "retained_bed")


def parse_csv(text):
    reader = csv.DictReader(
        io.StringIO(text.removeprefix("\ufeff"), newline=""), strict=True
    )
    try:
        headers = sorted(reader.fieldnames or [])
        if headers not in (sorted(COLUMNS), sorted((*COLUMNS, "attachment_hall"))):
            raise ValueError(f"Use the CSV header {','.join(COLUMNS)}.")
        applicants = []
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(
                    f"Check the number of columns on line {reader.line_num}."
                )
            values = {k: v.strip() for k, v in row.items()}
            if values.pop("label") != "SYNTHETIC":
                raise ValueError(f"Line {reader.line_num} must be labelled SYNTHETIC.")
            values["categories"] = (
                values["categories"].split("+") if values["categories"] else []
            )
            values["retained_bed"] = values["retained_bed"] or None
            values["attachment_hall"] = values.get("attachment_hall") or None
            try:
                applicants.append(Applicant.model_validate(values))
            except ValueError as exc:
                raise ValueError(f"Line {reader.line_num}: {exc}") from exc
    except csv.Error as exc:
        raise ValueError(f"Malformed CSV on line {reader.line_num}.") from exc
    if not applicants:
        raise ValueError("Include at least one synthetic applicant.")
    if len({p.id for p in applicants}) != len(applicants):
        raise ValueError("Each synthetic applicant ID must occur once.")
    return applicants
