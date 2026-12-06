import copy
import json
import unittest
from pathlib import Path
from scripts import ux

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.rows = ux.load()

    def test_schema(self):
        ux.validate(self.rows)

    def test_duplicate(self):
        self.rows[-1] = copy.deepcopy(self.rows[0])
        with self.assertRaises(ValueError):
            ux.validate(self.rows)

    def test_dangling(self):
        self.rows[0]["related_concepts"] = ["UX-999"]
        with self.assertRaises(ValueError):
            ux.validate(self.rows)

    def test_false_verified(self):
        self.rows[4]["source_verification_status"] = "verified"
        with self.assertRaises(ValueError):
            ux.validate(self.rows)

    def test_missing_baseline(self):
        from jsonschema import ValidationError
        self.rows.pop()
        with self.assertRaises((ValueError, ValidationError)):
            ux.validate(self.rows)

    def test_blank_and_invalid_date(self):
        from jsonschema import ValidationError
        for field, value in (("name_en", "  "), ("id", "UX-000")):
            rows = copy.deepcopy(self.rows)
            rows[0][field] = value
            with self.assertRaises(ValidationError):
                ux.validate(rows)
        rows = copy.deepcopy(self.rows)
        rows[0]["source_references"][0]["checked_on"] = "2026-02-30"
        with self.assertRaises(ValidationError):
            ux.validate(rows)

    def test_self_relation_and_alias_collision(self):
        rows = copy.deepcopy(self.rows)
        rows[0]["related_concepts"] = [rows[0]["id"]]
        with self.assertRaises(ValueError):
            ux.validate(rows)
        rows = copy.deepcopy(self.rows)
        rows[1]["aliases"].append(rows[0]["name_en"].upper())
        with self.assertRaises(ValueError):
            ux.validate(rows)

    def test_verified_requires_statement_coverage(self):
        rows = copy.deepcopy(self.rows)
        row = rows[0]
        row["source_verification_status"] = "verified"
        with self.assertRaises(ValueError):
            ux.validate(rows)
        # Synthetic fixture demonstrates the structural transition, not actual research.
        row["source_references"] = []
        for i, (scope, field) in enumerate((("definition", "definition"), ("design_recommendation", "acceptance_criteria")), 1):
            row["source_references"].append(dict(title="Fixture", organization="Fixture",
                url="https://example.com/fixture", claim="synthetic", kind="reference",
                checked_on="2026-12-07", claim_id=f"UX-001-C{i:02}", scope=scope,
                location="fixture section", source_version="fixture v1",
                limitations="synthetic only", verification_status="supported", supported_text=row[field]))
        ux.validate(rows)
        row["definition"] += " altered"
        with self.assertRaises(ValueError):
            ux.validate(rows)

    def test_exact(self):
        self.assertEqual(ux.search("UX-021")[0]["id"], "UX-021")
        self.assertEqual(ux.search("Scroll Restoration")[0]["id"], "UX-022")
        self.assertEqual(ux.search("触摸容差")[0]["id"], "UX-001")

    def test_negative(self):
        self.assertEqual(ux.search("quasar astrophysics"), [])
        self.assertEqual(ux.search(""), [])
        with self.assertRaises(ValueError):
            ux.search("anything", k=11)

    def test_golden(self):
        cases = json.loads((ux.ROOT / "knowledge/golden.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(query=case["query"]):
                ids = [r["id"] for r in ux.search(case["query"])]
                if case["expected"]:
                    self.assertIn(case["expected"][0], ids)
                else:
                    self.assertEqual(ids, [])

    def test_index(self):
        self.assertEqual((ux.ROOT / "docs/UX-KNOWLEDGE-INDEX.md").read_text(encoding="utf-8"), ux.index(self.rows))

if __name__ == "__main__":
    unittest.main()
