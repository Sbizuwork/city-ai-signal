"""Contract tests for the tracked observations and same-week update semantics."""
import copy
import json
import unittest
from pathlib import Path

from snapshot import validate, validate_dataset, replace_week

DATA = Path(__file__).resolve().parents[1] / "public" / "data.json"


def example():
    return {
        "week": "2026-12-07",
        "observed_on": "2026-12-13",
        "coverage": "Synthetic fixture for tests only",
        "roles": [{
            "id": "example-123",
            "company": "Example",
            "title": "AI Product Manager",
            "city": "Minneapolis",
            "region": "Twin Cities",
            "family": "Product",
            "evidence": "Own an agent platform",
            "url": "https://example.com/jobs/123",
            "themes": ["AI platforms", "AI agents"],
            "skills": ["APIs"],
        }],
    }


class SnapshotTests(unittest.TestCase):
    def test_stored_dataset_validates(self):
        data = json.loads(DATA.read_text())
        self.assertEqual(validate_dataset(data), data)

    def test_baseline_reproduces_dashboard_counts(self):
        data = json.loads(DATA.read_text())
        baseline = next(s for s in data["snapshots"] if s["week"] == "2026-12-07")
        rows = baseline["roles"]
        self.assertEqual((len(rows), len({r["company"] for r in rows})), (40, 7))
        self.assertEqual(len({t for r in rows for t in r["themes"]}), 13)
        city = [r for r in rows if r["city"] == "Minneapolis"]
        metro = [r for r in rows if r["region"] == "Twin Cities"]
        product = [r for r in rows if r["family"] == "Product"]
        self.assertEqual((len(city), len(metro), len(product)), (4, 32, 7))
        self.assertEqual(sum("AI platforms" in r["themes"] for r in rows), 13)
        self.assertEqual(sum("AI platforms" in r["themes"] for r in product), 3)
        self.assertEqual(sum(r["family"] == "Product" for r in city), 3)

    def test_duplicate_requisition_rejected(self):
        s = example()
        copy_row = copy.deepcopy(s["roles"][0])
        copy_row["id"] = "EXAMPLE-123"
        copy_row["url"] = "https://example.com/a-second-link"
        s["roles"].append(copy_row)
        with self.assertRaisesRegex(ValueError, "Duplicate requisition"):
            validate(s)

    def test_duplicate_source_rejected(self):
        s = example()
        copy_row = copy.deepcopy(s["roles"][0])
        copy_row["id"] = "example-other-id"
        s["roles"].append(copy_row)
        with self.assertRaisesRegex(ValueError, "Duplicate requisition"):
            validate(s)

    def test_observation_date_outside_week_rejected(self):
        s = example()
        s["observed_on"] = "2026-12-14"
        with self.assertRaisesRegex(ValueError, "within"):
            validate(s)

    def test_week_must_be_monday(self):
        s = example()
        s["week"] = "2026-12-08"
        with self.assertRaisesRegex(ValueError, "Monday"):
            validate(s)

    def test_evidence_required(self):
        s = example()
        s["roles"][0]["evidence"] = " "
        with self.assertRaisesRegex(ValueError, "nonempty"):
            validate(s)

    def test_https_only(self):
        for url in ("javascript:alert(1)", "http://example.com/jobs/123", "https://user@example.com/job"):
            with self.subTest(url=url):
                s = example()
                s["roles"][0]["url"] = url
                with self.assertRaisesRegex(ValueError, "HTTPS"):
                    validate(s)

    def test_duplicate_tags_rejected(self):
        s = example()
        s["roles"][0]["themes"].append("AI agents")
        with self.assertRaisesRegex(ValueError, "Duplicate tag"):
            validate(s)

    def test_unrecognized_region_rejected(self):
        s = example()
        s["roles"][0]["region"] = "Elsewhere"
        with self.assertRaisesRegex(ValueError, "region"):
            validate(s)

    def test_same_week_replaces_not_appends(self):
        first = example()
        data = {"market": "Minnesota", "snapshots": [first]}
        updated = example()
        updated["roles"] = []
        result = replace_week(data, updated)
        self.assertEqual(result["snapshots"], [updated])
        self.assertEqual(len(data["snapshots"][0]["roles"]), 1)

    def test_new_week_retains_history_and_allows_reobserved_role(self):
        first = example()
        second = copy.deepcopy(first)
        second.update(week="2026-12-14", observed_on="2026-12-14")
        result = replace_week({"market": "Minnesota", "snapshots": [second]}, first)
        self.assertEqual(result["snapshots"], [first, second])
        self.assertEqual(validate_dataset(result), result)

    def test_duplicate_weeks_in_store_rejected(self):
        first = example()
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_dataset({"market": "Minnesota", "snapshots": [first, first]})


if __name__ == "__main__":
    unittest.main()
