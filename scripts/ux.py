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
    from jsonschema import Draft202012Validator, FormatChecker
    from urllib.parse import urlsplit
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(records)
    ids = [r["id"] for r in records]
    required = {f"UX-{n:03}" for n in range(1, 71)}
    if len(ids) != len(set(ids)) or not required <= set(ids):
        raise ValueError("baseline UX-001..UX-070 must exist exactly once")
    owners = {}
    for row in records:
        rid = row["id"]
        if rid in row["related_concepts"] or not set(row["related_concepts"]) <= set(ids):
            raise ValueError("invalid relation: " + rid)
        aliases = [normalize(a.strip()) for a in row["aliases"]]
        if len(aliases) != len(set(aliases)):
            raise ValueError("normalized duplicate alias: " + rid)
        for term in set(aliases + [normalize(row[k].strip()) for k in ("name_en", "name_zh")]):
            owners.setdefault(term, []).append(row)
        evidence = row["source_references"]
        claim_ids = [s.get("claim_id") for s in evidence if s.get("claim_id")]
        if len(claim_ids) != len(set(claim_ids)):
            raise ValueError("duplicate claim ID: " + rid)
        for s in evidence:
            if not urlsplit(s["url"]).hostname:
                raise ValueError("invalid source URL: " + rid)
            if s.get("claim_id") and not s["claim_id"].startswith(rid + "-C"):
                raise ValueError("claim ID owner mismatch: " + rid)
        if row["source_verification_status"] == "verified":
            # Structural gate only: reviewers must independently establish source support.
            complete = {"claim_id", "scope", "location", "source_version", "limitations",
                        "verification_status", "supported_text"}
            for s in evidence:
                if not complete <= s.keys() or s["verification_status"] != "supported":
                    raise ValueError("incomplete verified evidence: " + rid)
            for scope, field in (("definition", "definition"), ("design_recommendation", "acceptance_criteria")):
                if not any(s["scope"] == scope and s["supported_text"] == row[field] for s in evidence):
                    raise ValueError("missing statement-bound evidence: " + rid + " " + scope)
        if row.get("implementation_status", "conceptual") != "conceptual" or row["maturity"] != "L1":
            raise ValueError("implementation promotion needs independent test evidence contract: " + rid)
    for term, group in owners.items():
        if len(group) > 1 and not all(term in r.get("shared_aliases", {}) for r in group):
            raise ValueError("unexplained shared alias: " + term)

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
    resolve_parser = sub.add_parser("resolve")
    resolve_parser.add_argument("query")
    resolve_parser.add_argument("--platform",choices=["web","ios","android","unknown"],default="unknown")
    resolve_parser.add_argument("--id",action="append",dest="selected")
    resolve_parser.add_argument("--k",type=int,default=4,choices=range(1,11))
    sub.add_parser("validate")
    sub.add_parser("index")
    sub.add_parser("anki")
    args = parser.parse_args()
    if args.command == "search":
        print(json.dumps(search(args.query,k=args.k), ensure_ascii=False, indent=2))
    elif args.command in ("validate","resolve"):
        from ux_patterns import validate_patterns, resolve
        records=load()
        patterns=json.loads((ROOT/"patterns/registry.json").read_text(encoding="utf-8"))
        validate(records)
        validate_patterns(patterns,records,ROOT)
        if args.command=="validate":
            print(f"{len(records)} knowledge IDs and {len(patterns)} patterns validated")
        else:
            selected=list(dict.fromkeys(args.selected or [r["id"] for r in search(args.query,records,k=args.k)]))
            print(json.dumps(resolve(records,patterns,selected,args.platform),ensure_ascii=False,indent=2))
    elif args.command == "index":
        print(index(load()), end="")
    else:
        writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
        for row in load():
            writer.writerow([row["definition"], row["id"]+" "+row["name_zh"]+" / "+row["name_en"]+"；"+row["acceptance_criteria"]])

if __name__ == "__main__":
    main()
