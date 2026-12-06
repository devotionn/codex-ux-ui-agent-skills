"""Structural Pattern checks and bounded knowledge-to-pattern resolution."""
import json
import re
from pathlib import Path

def validate_patterns(patterns, knowledge, root):
    ids = {r["id"] for r in knowledge}
    seen = set()
    root = Path(root).resolve()
    def path_check(path, prefix):
        candidate = (root/path).resolve()
        if not candidate.is_relative_to(root/prefix) or not candidate.is_file():
            raise ValueError("invalid pattern path: " + path)
        return candidate
    for p in patterns:
        pid=p["id"]
        if not re.fullmatch(r"PAT-[0-9]{3}",pid) or pid=="PAT-000" or pid in seen:
            raise ValueError("invalid or duplicate pattern ID: " + pid)
        seen.add(pid)
        related=set(p["knowledge_ids"])
        primary=set(p["primary_knowledge_ids"])
        if not primary or not primary <= related <= ids:
            raise ValueError("invalid knowledge linkage: " + pid)
        states=p["states"]
        if len(states)!=len(set(states)) or p["initial_state"] not in states:
            raise ValueError("invalid states: " + pid)
        edges=[]
        for edge in p["transitions"]:
            pair=edge.split(" -> ")
            if len(pair)!=2 or not set(pair)<=set(states):
                raise ValueError("invalid transition: " + pid)
            edges.append(pair)
        if len(edges)!=len({tuple(e) for e in edges}):
            raise ValueError("duplicate transition: " + pid)
        reachable={p["initial_state"]}
        for _ in states:
            reachable.update(b for a,b in edges if a in reachable)
        if reachable!=set(states):
            raise ValueError("unreachable states: " + pid)
        for key in ("problem","applicable","not_applicable","failure","accessibility","acceptance"):
            if not isinstance(p[key],str) or not p[key].strip():
                raise ValueError("blank pattern statement: " + pid)
        if not p["platforms"] or not set(p["platforms"]) <= {"web","ios","android"}:
            raise ValueError("invalid platform: " + pid)
        if not p["implementation_paths"] or p["implementation"] not in p["implementation_paths"]:
            raise ValueError("missing implementation: " + pid)
        for path in p["implementation_paths"]:
            if not path_check(path,"playground").read_text(encoding="utf-8").strip():
                raise ValueError("empty implementation: " + pid)
        if not p["checks"] or p["test"] not in {c["path"] for c in p["checks"]}:
            raise ValueError("missing acceptance test: " + pid)
        for check in p["checks"]:
            content=path_check(check["path"],"tests").read_text(encoding="utf-8")
            if not check["marker"].strip() or check["marker"] not in content:
                raise ValueError("missing test marker: " + pid)
        if p["maturity"]!="prototype":
            raise ValueError("promotion requires independent execution evidence: " + pid)

def resolve(knowledge, patterns, selected, platform):
    known={r["id"]:r for r in knowledge}
    if not set(selected)<=known.keys():
        raise ValueError("unknown knowledge ID")
    matches=[]
    for p in patterns:
        if platform in p["platforms"] and set(selected)&set(p["primary_knowledge_ids"]):
            matches.append({k:p[k] for k in ("id","name","applicable","not_applicable","acceptance","failure","implementation_paths","checks","maturity")})
    return {"knowledge":[known[k] for k in selected],"patterns":matches,
            "platform":platform,"status":"candidate" if matches else "no_matching_pattern",
            "limitations":"Lexical candidates only; inspect task and platform. No automatic correctness or maturity claim."}
