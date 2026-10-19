#!/usr/bin/env python3
"""
Negative audit: list source paragraphs that look like they should have produced a record but did not, so a reader
(or a reviewing model) can read only those. The reviewer's point: the model and the regex baseline share blind
spots, so reading where they disagree cannot find shared misses.
Two kinds of paragraph are listed:
  ESTIMATE  mentions an estimate, or compares a quantity "against" another, and no OUTPUT/SHOCK quote lies in it
  PRACTICE  mentions plucking, pruning or resting, and no PRACTICE (or SHOCK) quote lies in it
Usage: python3 audit_missed.py obs_pilot.jsonl out/obs_pilot_v3.jsonl review/audit_missed_v3.md
"""
import json, re, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0] or ".")
from extract_observations import norm
arts = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
res = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[2])}
EST = re.compile(r"\bestimat\w*|\d[\d,]*\s*(?:lb|cwt|bushels?)\.?[^.]{0,80}?\bagainst\b|\bagainst\b[^.]{0,40}\d[\d,]*\s*(?:lb|cwt)", re.I)
PRA = re.compile(r"\bpluck\w*|\bprun\w*|\bresting\b", re.I)
out, n = [], {"ESTIMATE": 0, "PRACTICE": 0}
for i, r in res.items():
    a = arts[i]
    for p in [p for p in re.split(r"\n\s*\n", a["text"]) if p.strip()]:
        np_ = norm(p)
        covered = lambda kinds: any(norm(qq) and norm(qq) in np_ for x in r["records"] if x["kind"] in kinds
                                    for qq in (x.get("quotes") or [x.get("quote", "")]))
        for tag, rx, kinds in (("ESTIMATE", EST, ("OUTPUT", "SHOCK")), ("PRACTICE", PRA, ("PRACTICE", "SHOCK"))):
            if rx.search(p) and not covered(kinds):
                n[tag] += 1
                out.append(f"### {tag} — {a['issue']} {a['title'][:60]}\n`{i}` · [scan]({a['pages'][0]['viewer_url']})\n\n> "
                           + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p))[:1200] + "\n")
with open(sys.argv[3], "w") as f:
    f.write(f"# Paragraphs with no matching record ({n['ESTIMATE']} estimate, {n['PRACTICE']} practice)\n\n" + "\n".join(out))
print(f"uncovered paragraphs: {n} -> {sys.argv[3]}")
