"""Descriptive retrieval metrics for the development golden set, not Agent evaluation."""
import json
from pathlib import Path
from statistics import mean
from time import perf_counter
import ux

def evaluate(cases, k=4):
    rows=ux.load()
    results=[]
    for case in cases:
        t=perf_counter()
        found=ux.search(case["query"],rows,k=k)
        elapsed=(perf_counter()-t)*1000
        ids=[r["id"] for r in found]
        expected=set(case["expected"])
        hits=expected.intersection(ids)
        ranks=[i+1 for i,item in enumerate(ids) if item in expected]
        results.append(dict(query=case["query"],expected=case["expected"],returned=ids,
            precision_at_k=len(hits)/k, recall_at_k=len(hits)/len(expected) if expected else None,
            reciprocal_rank=1/min(ranks) if ranks else 0, false_positives=len(set(ids)-expected),
            missed_ids=sorted(expected-hits), elapsed_ms=elapsed,
            context_bytes=len(json.dumps(found,ensure_ascii=False).encode("utf-8"))))
    positive=[r for r in results if r["expected"]]
    negative=[r for r in results if not r["expected"]]
    return dict(dataset="development golden (not held-out)",k=k,positive_count=len(positive),
        negative_count=len(negative),precision_at_k=mean(r["precision_at_k"] for r in positive),
        recall_at_k=mean(r["recall_at_k"] for r in positive),
        mrr=mean(r["reciprocal_rank"] for r in positive),
        negative_false_positives=sum(r["false_positives"] for r in negative),
        cases=results)

if __name__=="__main__":
    cases=json.loads((ux.ROOT/"knowledge/golden.json").read_text(encoding="utf-8"))
    print(json.dumps(evaluate(cases),ensure_ascii=False,indent=2))
