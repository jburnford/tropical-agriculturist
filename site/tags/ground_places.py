#!/usr/bin/env python3
"""Candidates for the most-named places that neither curated table covers: WikidataMCP vector search only.
Writes place_candidates.jsonl (name, articles, candidates) for review by eye; nothing is accepted automatically."""
import csv, json, pickle, sys, time, collections, pathlib
sys.path.insert(0, str(pathlib.Path.home() / "tropical/ner/persons/wd"))
import mcp_client as mc
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
c = collections.Counter()
for l in open(pathlib.Path.home() / "tropical/ner/mentions.jsonl"):
    seen = set()
    for m in json.loads(l)["mentions"]:
        if m["type"] == "PLACE":
            n = (m.get("norm") or m["text"]).strip()
            if n not in seen:
                seen.add(n); c[n] += 1
have = set()
for r in csv.DictReader([l for l in open(pathlib.Path.home() / "oe-worktrees/economist-parse/layer2_llm/economist/curated_economist_places.tsv") if not l.startswith("#")], delimiter="\t"):
    if r["qid"]: have.add(r["name_as_printed"])
for l in open(pathlib.Path.home() / "col_matching/data/kg/graph_stage3/places.jsonl"):
    r = json.loads(l)
    if r.get("qid"): have.add(r["place"])
done = {}
p = pathlib.Path("place_candidates.jsonl")
if p.exists():
    done = {json.loads(l)["name"]: 1 for l in p.open()}
mc.init()
with p.open("a") as f:
    for name, n in c.most_common(N):
        if name in have or name in done: continue
        cands = mc.search(name)[:6]
        f.write(json.dumps({"name": name, "articles": n, "cands": cands}, ensure_ascii=False) + "\n"); f.flush()
        time.sleep(0.25)
