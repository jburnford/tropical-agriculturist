#!/usr/bin/env python3
"""
Regression checks on the 20-article pilot, built from findings of the adversarial review of v2
(review/sol_review_pilot_v2.md) that were verified against the text. These are known cases, not an accuracy
estimate: passing them says the specific v2 errors are gone, nothing about errors elsewhere.
Usage: python3 regression_checks.py out/obs_pilot_v3.jsonl
"""
import json, re, sys
R = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
P = "vol0{}_tropicalagricult{}"

def recs(i, kind=None, **kw):
    out = []
    for r in R[i]["records"]:
        if kind and r["kind"] != kind: continue
        if all((v(r.get(k)) if callable(v) else r.get(k) == v) for k, v in kw.items()): out.append(r)
    return out

def q(r): return " ".join(r.get("quotes") or [r.get("quote", "")])

A1886, A1888 = "vol005_tropicalagricult18851886colo#1886-06#004", "vol008_tropicalagricult8188ceyl#1888-12#049"
PANAWAL, KELANI = "vol018_tropicalagricult1818ceyl#1899-05#127", "vol021_tropicalagricult2119ceyl#1902-06#086"
SUNNY, OUVAH = "vol021_tropicalagricult2119ceyl#1902-06#088", "vol022_tropicalagricult2219ceyl#1902-07#082"
TYSP, BATT = "vol022_tropicalagricult2219ceyl#1903-05#103", "vol022_tropicalagricult2219ceyl#1903-05#096"
NILG, SIMUL = "vol022_tropicalagricult2219ceyl#1903-05#043", "vol023_tropicalagricult2319ceyl#1904-04#088"
PROSP, FLORIDA = "vol015_tropicalagricult1518ceyl#1895-10#181", "vol015_tropicalagricult1518ceyl#1895-07#136"
price_words = re.compile(r"price|sales? amounted|realis|realiz|sold at|\bd\. nett|cents gross", re.I)

checks = [
    ("1886 never-reached estimate is a CROP shock", lambda: recs(A1886, "SHOCK", shock_type="CROP")),
    ("1888 75,000 vs 100,000 lb is a CROP shock", lambda: [r for r in recs(A1888, "SHOCK", shock_type="CROP") if "75,000" in q(r)]),
    ("1888 estimate is 130,000, not 150,000", lambda: not [r for r in recs(A1888, "OUTPUT") if r.get("estimate", "").startswith("150")]),
    ("1888 'threatened' 1882 is not realized DAMAGE", lambda: not [r for r in recs(A1888, "SHOCK", shock_type="DAMAGE") if "threatened" in q(r)]),
    ("Panawal £250 reserve is not a realized loss", lambda: not [r for r in recs(PANAWAL, "SHOCK") if "reserve" in q(r).lower()]),
    ("Kelani shortfall carries MANAGEMENT and WEATHER", lambda: [r for r in recs(KELANI, "SHOCK", shock_type="CROP") if {"MANAGEMENT", "WEATHER"} <= set(r["cause_class"])]),
    ("Kelani careful plucking is a PRACTICE", lambda: recs(KELANI, "PRACTICE")),
    ("Sunnygama finer plucking is a PRACTICE", lambda: recs(SUNNY, "PRACTICE", practice_type="FINER_PLUCKING")),
    ("Ouvah finer plucking is a PRACTICE", lambda: recs(OUVAH, "PRACTICE", practice_type="FINER_PLUCKING")),
    ("Sunnygama: Pambagama not given as 276,861 alone", lambda: not [r for r in recs(SUNNY, "OUTPUT") if re.sub(r"\s|lb\.?", "", r.get("actual") or r.get("quantity") or "") == "276,861"]),
    ("Tyspane weather is CONTEXTUAL, not EXPLICIT", lambda: [r for r in recs(TYSP, "SHOCK", shock_type="CROP") if r.get("attribution") == "CONTEXTUAL"]),
    ("no prices or sales as OUTPUT (5 articles)", lambda: not [r for i in (OUVAH, TYSP, BATT, NILG, SIMUL) for r in recs(i, "OUTPUT") if price_words.search(q(r)) and r.get("basis") != "FORECAST"]),
    ("High Forest price fall is a PRICE shock", lambda: recs(SIMUL, "SHOCK", shock_type="PRICE")),
    ("no company name or 'the estates' as estate/place", lambda: not [r for i in R for r in R[i]["records"] for f in ("estate", "place") if re.search(r"\bco\b|company|limited|ltd|^the estates$|company's", r.get(f, ""), re.I)]),
    ("1895-10 is a PROSPECTUS", lambda: R[PROSP]["doc"].get("report_type") == "PROSPECTUS"),
    ("1895-07 notes are not an ANNUAL_REPORT", lambda: R[FLORIDA]["doc"].get("report_type") not in ("ANNUAL_REPORT", "")),
]
ok = 0
for name, f in checks:
    try: res = bool(f())
    except KeyError as e: res = False; name += f" (missing article {e})"
    ok += res; print(("PASS " if res else "FAIL ") + name)
print(f"{ok}/{len(checks)} regression checks pass")
