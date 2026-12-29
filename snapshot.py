"""Validate weekly observations before replacing the dashboard's source JSON."""
import argparse
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

FILE = Path(__file__).parent / "public" / "data.json"
FIELDS = ("id", "company", "title", "city", "region", "family", "evidence", "url")
REGIONS = {"Twin Cities", "Greater Minnesota"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def iso_date(value):
    """Reject compact or otherwise ambiguous date encodings."""
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD dates")
    return day


def validate(s):
    if not isinstance(s, dict):
        raise ValueError("Snapshot must be an object")
    week = iso_date(s["week"])
    observed = iso_date(s["observed_on"])
    if week.weekday() != 0:
        raise ValueError("Snapshot week must be an ISO Monday")
    if not 0 <= (observed - week).days <= 6:
        raise ValueError("Observation date must be within its snapshot week")
    if not nonempty(s["coverage"]):
        raise ValueError("Provide a coverage note")
    if not isinstance(s["roles"], list):
        raise ValueError("roles must be a list")

    seen_ids, seen_urls = set(), set()
    for r in s["roles"]:
        if not isinstance(r, dict) or not all(nonempty(r.get(k)) for k in FIELDS):
            raise ValueError("Role fields must be nonempty text")
        if r["region"] not in REGIONS:
            raise ValueError("Unknown Minnesota region: " + r["region"])
        u = urlsplit(r["url"])
        if u.scheme != "https" or not u.hostname or u.username is not None:
            raise ValueError("Use an HTTPS employer source URL without credentials")
        key = r["id"].strip().casefold()
        if key in seen_ids or r["url"] in seen_urls:
            raise ValueError("Duplicate requisition ID or source URL: " + r["id"])
        seen_ids.add(key)
        seen_urls.add(r["url"])
        for k in ("themes", "skills"):
            values = r.get(k)
            if not isinstance(values, list) or not values or not all(nonempty(v) for v in values):
                raise ValueError("Provide nonempty themes and skills")
            if len({v.strip().casefold() for v in values}) != len(values):
                raise ValueError("Duplicate tag in " + k)
        if "work_mode" in r and not nonempty(r["work_mode"]):
            raise ValueError("Work mode must be nonempty if provided")
        if "closes_on" in r:
            iso_date(r["closes_on"])
    return s


def validate_dataset(data):
    if not isinstance(data, dict) or not nonempty(data.get("market")):
        raise ValueError("Provide a market name")
    snapshots = data.get("snapshots")
    if not isinstance(snapshots, list) or not snapshots:
        raise ValueError("Provide at least one snapshot")
    weeks = [validate(s)["week"] for s in snapshots]
    if weeks != sorted(set(weeks)):
        raise ValueError("Snapshot weeks must be unique and chronological")
    return data


def replace_week(data, incoming):
    validate_dataset(data)
    validate(incoming)
    # A rescan within a week replaces that week. It is not another data point.
    by_week = {s["week"]: s for s in data["snapshots"]}
    by_week[incoming["week"]] = incoming
    return {**data, "snapshots": [by_week[w] for w in sorted(by_week)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", nargs="?", help="JSON file with one weekly observation")
    parser.add_argument("--check", action="store_true", help="Validate stored observations without writing")
    args = parser.parse_args()
    if args.check == bool(args.snapshot):
        parser.error("provide either --check or a snapshot file, not both")
    data = validate_dataset(json.loads(FILE.read_text()))
    if args.check:
        print(f"Validated {len(data['snapshots'])} snapshot(s), "
              f"{sum(len(s['roles']) for s in data['snapshots'])} observed postings")
        return
    incoming = json.loads(Path(args.snapshot).read_text())
    updated = replace_week(data, incoming)
    temp = FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n")
    temp.replace(FILE)
    print(f"Saved {incoming['week']}: {len(incoming['roles'])} postings")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError) as e:
        raise SystemExit(f"Cannot validate or save snapshot: {e}")
