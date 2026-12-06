"""Deterministic retrieval evaluation; not independent Agent evaluation."""
import argparse
import json
from statistics import mean
from time import perf_counter
try:
    from . import ux
except ImportError:
    import ux

def evaluate(cases, k=4, retriever=None, records=None):
    rows = ux.load() if records is None else records
    retrieve = ux.search if retriever is None else retriever
    results = []
    for case in cases:
        must = set(case.get("must_retrieve", case.get("expected", [])))
        optional = set(case.get("optional_relevant", []))
        forbidden = set(case.get("must_not_retrieve", []))
        critical = set(case.get("critical_knowledge", []))
        known = {row["id"] for row in rows}
        if (must & optional or (must | optional) & forbidden or not critical <= must or
                not (must | optional | forbidden) <= known):
            raise ValueError("invalid relevance labels: " + case["query"])
        relevant = must | optional
        t = perf_counter()
        found = retrieve(case["query"], rows, k=k)
        elapsed = (perf_counter() - t) * 1000
        ids = [r["id"] for r in found]
        if len(ids) > k or len(ids) != len(set(ids)) or not set(ids) <= known:
            raise ValueError("invalid retrieval output")
        hits = relevant.intersection(ids)
        ranks = [i+1 for i, item in enumerate(ids) if item in relevant]
        results.append(dict(id=case.get("id"), query=case["query"], expected=sorted(must),
            optional=sorted(optional), returned=ids, relevant_count=len(relevant),
            hit_count=len(hits), must_count=len(must), must_hit_count=len(must.intersection(ids)),
            critical_count=len(critical), critical_missed=sorted(critical-set(ids)),
            forbidden_hits=sorted(forbidden.intersection(ids)),
            precision_at_k=len(hits)/k, recall_at_k=len(hits)/len(relevant) if relevant else None,
            reciprocal_rank=1/min(ranks) if ranks else 0,
            false_positives=len(set(ids)-relevant), missed_ids=sorted(must-set(ids)),
            elapsed_ms=elapsed, context_bytes=len(json.dumps(found, ensure_ascii=False).encode("utf-8"))))
    positive = [r for r in results if r["relevant_count"]]
    negative = [r for r in results if not r["relevant_count"]]
    count = lambda key: sum(r[key] for r in results)
    ratio = lambda a,b: a/b if b else None
    returned = sum(len(r["returned"]) for r in results)
    critical_miss = sum(len(r["critical_missed"]) for r in results)
    forbidden_hits = sum(len(r["forbidden_hits"]) for r in results)
    negative_fp = sum(bool(r["returned"]) for r in negative)
    return dict(k=k, positive_count=len(positive), negative_count=len(negative),
        precision_at_k=mean(r["precision_at_k"] for r in positive) if positive else None,
        recall_at_k=mean(r["recall_at_k"] for r in positive) if positive else None,
        mrr=mean(r["reciprocal_rank"] for r in positive) if positive else None,
        returned_precision=ratio(count("hit_count"),returned),
        must_retrieve_coverage=ratio(count("must_hit_count"),count("must_count")),
        critical_miss_rate=ratio(critical_miss,count("critical_count")),
        forbidden_retrieval_rate=ratio(forbidden_hits,returned),
        negative_query_false_positive_rate=ratio(negative_fp,len(negative)),
        critical_miss_count=critical_miss, forbidden_retrieval_count=forbidden_hits,
        negative_query_false_positive_count=negative_fp,
        negative_false_positives=sum(r["false_positives"] for r in negative),
        returned_count=returned, hit_count=count("hit_count"), must_count=count("must_count"),
        must_hit_count=count("must_hit_count"), critical_count=count("critical_count"),
        mean_latency_ms=mean(r["elapsed_ms"] for r in results) if results else None,
        context_bytes=count("context_bytes"), context_tokens=None, cases=results)

def gate(report, thresholds):
    failures = []
    coverage = report["must_retrieve_coverage"]
    if coverage is None or coverage < thresholds["must_retrieve_coverage"]:
        failures.append("must_retrieve_coverage")
    for key in ("critical_miss_count", "forbidden_retrieval_count", "negative_query_false_positive_count"):
        if report[key] > thresholds[key]:
            failures.append(key)
    return failures

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--legacy", action="store_true", help="historical dataset; no new gate")
    args = parser.parse_args()
    filename = "golden.json" if args.legacy else "development-v1.1.json"
    data = json.loads((ux.ROOT/"knowledge"/filename).read_text(encoding="utf-8"))
    report = evaluate(data if args.legacy else data["cases"], k=4 if args.legacy else data["k"])
    report["dataset"] = "legacy development" if args.legacy else data["version"]
    report["gate_failures"] = [] if args.legacy else gate(report,data["gates"])
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return int(bool(report["gate_failures"]))

if __name__ == "__main__":
    raise SystemExit(main())
