"""Local UX registry CLI; no network or model calls."""
import argparse
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "knowledge" / "registry.json"
SCHEMA = ROOT / "knowledge" / "schema.json"

def load():
    return json.loads(DATA.read_text(encoding="utf-8"))

def normalize(value):
    return unicodedata.normalize("NFKC", value).casefold()

def units(value):
    value = normalize(value)
    words = set(re.findall(r"[a-z0-9]+", value))
    for chunk in re.findall(r"[\u3400-\u9fff]+", value):
        words.update(chunk[i:i+2] for i in range(len(chunk)-1))
    return words

def search(query, records=None, k=4):
    if not 1 <= k <= 10:
        raise ValueError("k must be 1..10")
    q = normalize(query.strip())
    if not q:
        return []
    qtokens = units(q)
    hits = []
    for row in load() if records is None else records:
        names = [row["id"], row["name_zh"], row["name_en"]]
        terms = names + row["aliases"]
        exact = max((12 if normalize(t) in q or q == normalize(t) else 0 for t in terms), default=0)
        lexical = max((len(qtokens & units(t)) for t in terms), default=0)
        body = len(qtokens & units(row["definition"] + " " + row["acceptance_criteria"]))
        score = exact + 3 * lexical + min(body, 3)
        if score >= 4:
            hits.append((score, row))
    hits.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    return [dict(row, retrieval_score=score) for score, row in hits[:k]]

def validate(records):
    from jsonschema import Draft202012Validator
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(records)
    ids = [r["id"] for r in records]
    if sorted(ids) != [f"UX-{n:03}" for n in range(1, 71)]:
        raise ValueError("IDs must cover UX-001..UX-070 exactly once")
    for row in records:
        if row["id"] in row["related_concepts"] or not set(row["related_concepts"]) <= set(ids):
            raise ValueError("invalid relation: " + row["id"])
        if row["source_verification_status"] == "verified":
            raise ValueError("v1 has no complete per-claim source audit; verified is gated")

def index(records):
    return "\n".join(["# UX Knowledge Index", "", "| ID | 中文 | English | Domain | Source |", "|---|---|---|---|---|"] + [
        "| " + " | ".join(row[key].replace("|", "\\|") for key in ("id","name_zh","name_en","domain","source_verification_status")) + " |"
        for row in records]) + "\n"

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--k", type=int, default=4, choices=range(1,11))
    sub.add_parser("validate")
    sub.add_parser("index")
    sub.add_parser("anki")
    args = parser.parse_args()
    if args.command == "search":
        print(json.dumps(search(args.query,k=args.k), ensure_ascii=False, indent=2))
    elif args.command == "validate":
        validate(load())
        print("70 stable IDs validated")
    elif args.command == "index":
        print(index(load()), end="")
    else:
        writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        for row in load():
            writer.writerow([row["definition"], row["id"]+" "+row["name_zh"]+" / "+row["name_en"]+"；"+row["acceptance_criteria"]])

if __name__ == "__main__":
    main()
