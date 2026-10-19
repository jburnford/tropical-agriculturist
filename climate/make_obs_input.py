#!/usr/bin/env python3
"""
Select the two series for observation extraction (company reports, district/planting reports) from the
canonical articles, by title, with the same patterns as series_sizes.py.
Issues 1885-1910 only (TEST_DESIGN.md population; a report is printed up to a year after its period).
Writes obs_input.jsonl (all) and, only if it does not exist yet, obs_pilot.jsonl (first-unit check: 12 company + 8 district reports,
seeded sample from the id-sorted list, so it is reproducible).
Usage: python3 make_obs_input.py ../articles/articles.jsonl
"""
import json, re, sys, random
COMPANY = re.compile(r'\b(?:COMPANY|CO\.)[, ]*(?:LIMITED|LTD)|\bLIMITED\b|\bESTATES? CO|\bTEA CO\b|DIRECTORS.? REPORT|GENERAL MEETING|SHAREHOLDERS', re.I)
DISTRICT = re.compile(r'PLANTING (?:REPORT|NOTES)|UP-?COUNTRY PLANTING|PLANTING REPORTS?', re.I)
KEEP = ("id", "doc", "issue", "volume", "part", "title", "byline", "words", "pages", "segments", "text")

sel = []
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get("canonical") or a.get("kind", "article") != "article" or a["words"] < 40:
        continue
    if not "1885" <= a["issue"][:4] <= "1910":    # TEST_DESIGN.md: reporting periods ending 1885-1909 (+1 year to print)
        continue
    series = "company" if COMPANY.search(a["title"]) else "district" if DISTRICT.search(a["title"]) else None
    if series:
        r = {k: a.get(k) for k in KEEP}; r["series"] = series; sel.append(r)
sel.sort(key=lambda r: r["id"])
with open("obs_input.jsonl", "w") as f:
    for r in sel: f.write(json.dumps(r, ensure_ascii=False) + "\n")
import os
if os.path.exists("obs_pilot.jsonl"):        # the pilot is frozen (md5 47241720): regression checks and v1-v3 comparisons use it
    pilot = [json.loads(l) for l in open("obs_pilot.jsonl")]
else:
    rng = random.Random(20261018)
    comp = [r for r in sel if r["series"] == "company" and "1895" <= r["issue"][:4] <= "1904"]
    dist = [r for r in sel if r["series"] == "district"]
    pilot = rng.sample(comp, 12) + rng.sample(dist, 8)
    with open("obs_pilot.jsonl", "w") as f:
        for r in pilot: f.write(json.dumps(r, ensure_ascii=False) + "\n")
print(f"input {len(sel)} articles, {sum(r['words'] for r in sel):,} words "
      f"(company {sum(r['series'] == 'company' for r in sel)}, district {sum(r['series'] == 'district' for r in sel)}); "
      f"pilot {len(pilot)} articles, {sum(r['words'] for r in pilot):,} words")
