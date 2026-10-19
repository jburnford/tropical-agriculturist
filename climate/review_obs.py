#!/usr/bin/env python3
"""
Summarise and lay out extract_observations.py output for reading against the source.
Usage: python3 review_obs.py obs_pilot.jsonl out/obs_pilot.jsonl review/obs_pilot.md
Prints counts (kinds, quote_found, cause classes, errors) and writes a markdown page: per article, the
title, issue, scan link, and every record with its quote.
"""
import json, sys, collections
inp, outp, md = sys.argv[1:4]
arts = {json.loads(l)["id"]: json.loads(l) for l in open(inp)}
res = [json.loads(l) for l in open(outp)]
K = collections.Counter(); C = collections.Counter(); nf = 0; cf = 0; cq = 0; err = 0; n = 0; sec = 0; w = 0
for r in res:
    err += len(r["errors"]); sec += r["seconds"]; w += r["words"] or 0
    for x in r["records"]:
        n += 1; K[x["kind"]] += 1; nf += not x["quote_found"]
        if x["kind"] == "SHOCK":
            for c in x["cause_class"] or ["(none given)"]: C[c] += 1
        if x["cause_quote"]: cq += 1; cf += not x["cause_found"]
print(f"articles {len(res)}/{len(arts)}, words {w:,}, records {n} ({n / max(w, 1) * 1000:.1f} per 1,000 words), chunk errors {err}")
print("kinds", dict(K)); print(f"quote not found in text: {nf}/{n}; cause quote not found: {cf}/{cq}")
print("SHOCK cause classes", C.most_common())
with open(md, "w") as f:
    f.write(f"# Observation pilot review\n\n{len(res)} articles, {n} records. ✗ = quote not found verbatim in the text.\n\n")
    for r in sorted(res, key=lambda r: r["id"]):
        a = arts[r["id"]]
        f.write(f"## {a['issue']} — {a['title']} ({a['series']}, {a['words']} words)\n\n[scan]({a['pages'][0]['viewer_url']}) · `{a['id']}`"
                + (f" · doc: {r['doc']}" if r.get("doc") else "") + "\n\n")
        if not r["records"]: f.write("_no records_\n\n")
        for x in r["records"]:
            mark = "" if x["quote_found"] else " ✗"
            cause = f" — cause: {'/'.join(x['cause_class']) or 'none'}" + (f" (“{x['cause_quote']}”)" if x["cause_quote"] else "") if x["kind"] == "SHOCK" else ""
            meta = "; ".join(f"{k}: {x[k]}" for k in ("company", "estate", "district", "place", "period", "speaker", "source", "event") if x.get(k) not in (None, ""))
            qs = x.get("quotes") or [x.get("quote", "")]
            sub = "/".join(v for v in (x.get("shock_type"), x.get("weather_type"), x.get("extraction_type"), x.get("practice_type"), x.get("basis"), x.get("status"), x.get("attribution"), x.get("effect")) if v)
            nums = "; ".join(f"{k}: {x[k]}" for k in ("crop", "actual", "estimate", "previous", "unit", "quantity") if x.get(k))
            f.write(f"- **{x['kind']}**{mark} [{sub}] {x['what']}{cause}  \n  " + "  \n  ".join(f"“{qq}”" for qq in qs)
                    + (f"  \n  _{nums}_" if nums else "") + (f"  \n  _{meta}_" if meta else "") + "\n")
        f.write("\n")
