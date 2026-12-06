import copy
import json
import unittest
from scripts import ux, ux_patterns

class PatternTests(unittest.TestCase):
    def setUp(self):
        self.records=json.loads((ux.ROOT/"patterns/registry.json").read_text(encoding="utf-8"))
        self.knowledge=ux.load()
    def validate(self, records):
        ux_patterns.validate_patterns(records,self.knowledge,ux.ROOT)
    def test_patterns(self):
        self.validate(self.records)
    def test_invalid_contracts_fail(self):
        for key,value in (("knowledge_ids",["UX-999"]),("initial_state","missing"),
                          ("transitions",["reading -> missing"]),("implementation_paths",["../README.md"]),
                          ("checks",[{"path":"tests/browser.mjs","marker":"nonexistent assertion marker"}]),
                          ("maturity","tested")):
            rows=copy.deepcopy(self.records)
            rows[0][key]=value
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.validate(rows)
        rows=copy.deepcopy(self.records)
        rows[0]["states"].append("unreachable")
        with self.assertRaises(ValueError):
            self.validate(rows)
    def test_duplicate_pattern(self):
        with self.assertRaises(ValueError):
            self.validate(self.records+[self.records[0]])
    def test_resolve_with_platform_and_primary_knowledge(self):
        for ids,platform,expected in [(["UX-021"],"web",["PAT-001"]),
                                     (["UX-022"],"web",[]),(["UX-021"],"ios",[]),
                                     (["UX-031"],"web",["PAT-002"])]:
            result=ux_patterns.resolve(self.knowledge,self.records,ids,platform)
            self.assertEqual([p["id"] for p in result["patterns"]],expected)
        with self.assertRaises(ValueError):
            ux_patterns.resolve(self.knowledge,self.records,["UX-999"],"web")
