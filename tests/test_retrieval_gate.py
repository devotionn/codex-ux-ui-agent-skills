import unittest
from scripts import ux_metrics

class RetrievalGateTests(unittest.TestCase):
    def setUp(self):
        self.rows = [{"id":"UX-001"},{"id":"UX-002"}]
        self.cases = [
            {"query":"critical","must_retrieve":["UX-001"],"critical_knowledge":["UX-001"],
             "must_not_retrieve":["UX-002"]},
            {"query":"unrelated","must_retrieve":[]}
        ]
        self.gates = dict(must_retrieve_coverage=1,critical_miss_count=0,
                          forbidden_retrieval_count=0,negative_query_false_positive_count=0)
    def test_healthy(self):
        def good(q, rows, k):
            return rows[:1] if q=="critical" else []
        report = ux_metrics.evaluate(self.cases,retriever=good,records=self.rows)
        self.assertEqual(ux_metrics.gate(report,self.gates),[])
        self.assertEqual(report["precision_at_k"],.25)
        self.assertEqual(report["returned_precision"],1)
    def test_broken_retrieval_fails_all_gates(self):
        def broken(q, rows, k):
            return rows[1:]
        report=ux_metrics.evaluate(self.cases,retriever=broken,records=self.rows)
        self.assertEqual(set(ux_metrics.gate(report,self.gates)),set(self.gates))
        self.assertEqual(report["critical_miss_rate"],1)
        self.assertEqual(report["negative_query_false_positive_rate"],1)
