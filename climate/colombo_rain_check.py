#!/usr/bin/env python3
"""
OCR check on numbers without a human gold: the monthly "Rainfall Return for Colombo" (Supplied by the
Surveyor-General, 1899-1904) reprints the previous five or six years in every issue, so each (year, month) value
was printed, and OCR'd, many times on different pages. Two context-free checks:
  1. repeat agreement: do all printings of a (year, month) value read the same?
  2. column sums: do the twelve months add up to the printed Total (only complete years)?
Usage: python3 colombo_rain_check.py ../articles/articles.jsonl [values.tsv]
"""
import json, re, sys, collections
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
num = re.compile(r"^\d{1,3}\.\d{2}$")
cell = re.compile(r"<t[hd][^>]*>(.*?)</t[hd]>", re.S)

def cells(row):
    return [re.sub(r"<[^>]+>|\*", "", c).strip() for c in cell.findall(row)]

vals = collections.defaultdict(list)          # (col_label, month) -> [(value, issue)]
sums = []                                      # (issue, col, sum_of_months, printed_total)
degenerate = []                                # issues whose table repeats one row down the months
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get("canonical"): continue
    t = a["text"]
    for m in re.finditer(r"RAINFALL RETURN FOR COLOMB", t):
        tab = t[m.end():m.end() + 6000]
        tab = tab[tab.find("<table"):tab.find("</table>")]
        rows = re.findall(r"<tr>(.*?)</tr>", tab, re.S)
        if not rows: continue
        head = [re.sub(r"[^\w ]", "", h).strip() for h in cells(rows[0])]
        if head and head[0] == "": head = head[1:]          # 1901-04 layout has an empty corner cell; 1899-1900 does not
        if not any(re.fullmatch(r"1[89]\d\d", h) for h in head): continue
        got = {}
        for r in rows:
            c = cells(r)
            if not c: continue
            label = re.sub(r"[^A-Za-z]", "", c[0])
            mon = next((mo for mo in MONTHS if label.lower().startswith(mo[:3].lower())), None)
            if mon or label.lower().startswith("total"):
                got[mon or "Total"] = c[1:]
        mrows = [tuple(got[mo]) for mo in MONTHS if mo in got]
        if len(mrows) >= 6 and len(set(mrows)) <= len(mrows) // 2:   # months repeating one row of numbers
            degenerate.append(a["issue"]); continue
        for j, h in enumerate(head):
            col = h if re.fullmatch(r"1[89]\d\d", h) else ("Average" if h.lower().startswith("av") else None)
            if not col: continue
            ms = [got.get(mo, [None] * 99)[j] if j < len(got.get(mo, [])) else None for mo in MONTHS]
            for mo, v in zip(MONTHS, ms):
                if v and num.match(v): vals[(col, mo)].append((v, a["issue"]))
            tot = got.get("Total", [])
            if all(v and num.match(v) for v in ms) and j < len(tot) and num.match(tot[j] or ""):
                sums.append((a["issue"], col, round(sum(float(v) for v in ms), 2), float(tot[j])))

keys = [k for k in vals if k[0] != "Average"]
multi = [k for k in keys if len(vals[k]) >= 2]
agree = [k for k in multi if len({v for v, _ in vals[k]}) == 1]
print(f"(year, month) values read: {len(keys)}; printed 2+ times: {len(multi)}; all printings agree: {len(agree)} "
      f"({100 * len(agree) / max(len(multi), 1):.1f}%); printings per value: median "
      f"{sorted(len(vals[k]) for k in multi)[len(multi) // 2] if multi else 0}")
for k in sorted(set(multi) - set(agree)):
    c = collections.Counter(v for v, _ in vals[k])
    print("  DISAGREE", k, dict(c), "minority in:", [i for v, i in vals[k] if c[v] < max(c.values())])
print(f"degenerate tables (one row repeated down the months), not used: {len(degenerate)} {degenerate}")
ok = [s for s in sums if abs(s[2] - s[3]) <= 0.02]
print(f"column sums checked: {len(sums)}; match printed total (±0.02): {len(ok)}")
for s in sums:
    if abs(s[2] - s[3]) > 0.02: print("  SUM MISMATCH", s)
if len(sys.argv) > 2:
    with open(sys.argv[2], "w") as f:
        f.write("year\tmonth\tinches\tprintings\tagreeing\tissues\n")
        for k in sorted(keys):
            c = collections.Counter(v for v, _ in vals[k]); v, n = c.most_common(1)[0]
            f.write(f"{k[0]}\t{k[1]}\t{v}\t{len(vals[k])}\t{n}\t{','.join(sorted({i for _, i in vals[k]}))}\n")

# per-printing error rate against the majority reading (values printed 3+ times with a strict majority)
tot = wrong = decided = 0
for k in multi:
    c = collections.Counter(v for v, _ in vals[k]); n = sum(c.values()); v, top = c.most_common(1)[0]
    if n >= 3 and top > n / 2:
        decided += 1; tot += n; wrong += n - top
print(f"values with a strict majority over 3+ printings: {decided}; printings {tot}; "
      f"differ from majority: {wrong} ({100 * wrong / max(tot, 1):.1f}% of single readings)")
