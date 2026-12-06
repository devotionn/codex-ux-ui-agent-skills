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
