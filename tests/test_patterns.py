import json
import unittest
from pathlib import Path
from scripts import ux

class PatternTests(unittest.TestCase):
    def test_patterns(self):
        records=json.loads((ux.ROOT/"patterns/registry.json").read_text(encoding="utf-8"))
        ids={r["id"] for r in ux.load()}
        self.assertEqual(len({r["id"] for r in records}),len(records))
        for r in records:
            self.assertTrue(set(r["knowledge_ids"]) <= ids)
            self.assertTrue(r["knowledge_ids"])
            self.assertIn(r["maturity"],{"prototype"})
            for path in ("implementation","test"):
                self.assertTrue((ux.ROOT/r[path]).is_file(),r[path])
            for transition in r["transitions"]:
                self.assertTrue(set(transition.split(" -> ")) <= set(r["states"]))
