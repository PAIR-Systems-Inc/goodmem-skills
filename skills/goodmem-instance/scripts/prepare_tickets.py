"""Convert resolved support tickets to reviewable GoodMem input. Makes no API calls."""

import argparse
import csv
import json
import shutil
import sys
import tempfile
import uuid


def records(path, space_id, source):
    fields = ("ticket_id", "status", "version", "problem", "resolution")
    seen = set()
    with open(path, encoding="utf-8-sig", newline="") as export:
        reader = csv.DictReader(export, strict=True)
        columns = reader.fieldnames or []
        if len(set(columns)) != len(columns) or not set(fields).issubset(columns):
            raise ValueError("Expected unique column names including " + ", ".join(fields))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"CSV row ending on line {reader.line_num} has the wrong column count")
            if row["status"].strip().casefold() != "resolved":
                continue
            ticket, version, problem, resolution = (
                row[field].strip() for field in ("ticket_id", "version", "problem", "resolution")
            )
            if not all((ticket, version, problem, resolution)) or ticket in seen:
                raise ValueError(f"Incomplete or duplicate resolved ticket on line {reader.line_num}")
            seen.add(ticket)
            identity = json.dumps([source, ticket], ensure_ascii=False)
            yield {
                "id": str(uuid.uuid5(space_id, identity)),
                "metadata": {"source": source, "ticket_id": ticket, "version": version},
                "content": f"Ticket {ticket} (version {version})\nProblem: {problem}\nResolution: {resolution}",
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--space-id", required=True, type=uuid.UUID)
    parser.add_argument("--source", required=True, help="Stable name of the source ticket system or project")
    args = parser.parse_args()
    csv.field_size_limit(sys.maxsize)
    try:
        # Validate the whole export before releasing any rows to an importer.
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as prepared:
            for record in records(args.csv_file, args.space_id, args.source):
                print(json.dumps(record, ensure_ascii=False), file=prepared)
            prepared.seek(0)
            shutil.copyfileobj(prepared, sys.stdout)
    except (OSError, ValueError, csv.Error) as exc:
        sys.exit(f"Ticket preparation failed: {exc}")


if __name__ == "__main__":
    main()
