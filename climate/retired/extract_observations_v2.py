#!/usr/bin/env python3
"""
Observation extraction for the climate-history framework (see INVENTORY.md): from company reports and
district/planting reports, pull WEATHER, SHOCK and EXTRACTION claims, each with a verbatim quote and, for
shocks, the cause the text gives. Same server setup as ../ner/extract_entities.py (OpenAI-compatible vLLM,
thinking off, chunks at paragraph boundaries, halve-and-retry on an unparsable answer).

Provenance guard: every record must quote the text. `quote_found` / `cause_found` record whether the quote
occurs in the chunk (case- and whitespace-insensitive). A record whose quote is not in the text is kept but
flagged, never silently trusted.

Output: one line per article {id, issue, records:[...], chunks, words, seconds, errors}. Resumable.
Usage: extract_observations.py --base-url URL --model NAME --in obs_input.jsonl --out obs.jsonl [--parallel 32]
"""
import argparse, json, re, time, urllib.request, concurrent.futures as cf
CHUNK_WORDS = 2000
TABLE_CHUNK_WORDS = 900
KINDS = ["WEATHER", "OUTPUT", "SHOCK", "EXTRACTION"]
SHOCK_TYPES = ["CROP", "DAMAGE", "PEST_DISEASE", "HEALTH", "LABOUR", "FOOD", "PRICE"]
CAUSES = ["WEATHER", "DISEASE_PEST", "LABOUR", "MANAGEMENT", "MARKET", "POLICY", "OTHER"]
SYSTEM = """You read company reports and district planting reports printed in The Tropical Agriculturist (Colombo), a
plantation journal, 1881-1945. The text is OCR of old print; keep wording as printed. Extract every claim of the
four kinds below. Return a JSON array, one object per claim:
  "kind":        WEATHER, OUTPUT, SHOCK or EXTRACTION
  "quote":       the words of the text that make the claim, COPIED EXACTLY (one sentence or less, at most 300 characters)
  "what":        a plain-English summary in at most 15 words
  "place":       the estate(s), district or place the claim is about, as printed; a geographical or estate name, never
                 the company's name; else ""
  "period":      the time the claim refers to, as printed ("the last four months of the year", "1901", "the past season"), else ""
  "quantity":    a number with its unit, as printed ("102,000 lb", "16.81 inches", "350 acres", "1,200 coolies"), else ""
  "speaker":     who makes the claim, as printed ("the Directors", "the Chairman", "Mr. Scott", "our correspondent",
                 a signature at the end of a letter), else ""
  "shock_type":  SHOCK only: one of CROP, DAMAGE, PEST_DISEASE, HEALTH, LABOUR, FOOD, PRICE, else ""
  "cause_quote": SHOCK only: the words of the text giving the cause, COPIED EXACTLY, else ""
  "cause_class": SHOCK only: a list drawn from WEATHER, DISEASE_PEST, LABOUR, MANAGEMENT, MARKET, POLICY, OTHER;
                 [] if the text gives no cause. Never guess a cause the text does not state.
Kinds:
  WEATHER     weather actually experienced in a stated period or place: rain or rainfall amounts, drought, dry or wet
              spells, floods, storms, wind, hail, frost, temperature, the monsoon's onset, failure or strength.
              NOT general descriptions of a district's climate or its suitability for a crop.
  OUTPUT      a stated crop or yield for a period, whether up or down: lb of made tea, lb per acre, bushels, cwt, lb of
              bark or rubber; with the estimate or previous year if the text gives it in the same place.
  SHOCK       a reported harm or setback that actually happened: crop or yield below the estimate or the previous year
              (CROP), damage to crops, land, roads or buildings (DAMAGE), a pest or disease attack (PEST_DISEASE),
              sickness or deaths among labourers (HEALTH), labour shortage or loss on coolie advances (LABOUR), food
              scarcity or dear rice (FOOD), a fall in prices or a worse exchange (PRICE). A setback and all the causes
              the text gives for it are ONE record: put every cause in cause_class, do not make one record per cause.
              NOT a shock: statements that harm did NOT happen ("very little damage"), forecasts, or one crop
              replacing another (that is EXTRACTION).
  EXTRACTION  resource use or land change: acres opened, cleared, planted, felled, abandoned, bought or sold, or turned
              from one crop to another; forest or jungle felled or burnt; firewood or fuel used, bought or planted;
              manure or fertiliser applied or bought (say which); labour force size, recruitment or immigration; rice
              bought or issued to labourers. NOT sales, prices, or money spent on buildings and machinery.
Cause classes: WEATHER (rain, drought, wind, season); DISEASE_PEST (blight, Helopeltis, leaf disease, insects);
  LABOUR (shortage, sickness, desertion); MANAGEMENT (the estate's own choices: pruning, finer plucking, resting
  fields, cultivation or manuring decisions, selling or abandoning land); MARKET (prices, exchange, demand, freight);
  POLICY (government action, taxes, ordinances); OTHER.
Rules: one object per distinct claim; copy quotes exactly; do not infer; skip balance sheets and accounts tables unless
a row states acreage, crop, labour, fuel or manure; if there are no such claims answer [].
Answer with the JSON array only, no commentary."""

def chunks(text, limit=None):
    if limit is None:
        rows = text.count("<tr>") + text.count("\n|")
        limit = TABLE_CHUNK_WORDS if rows > 20 else CHUNK_WORDS
    paras = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    out, cur, n = [], [], 0
    for p in paras:
        w = len(p.split())
        if cur and n + w > limit:
            out.append("\n\n".join(cur)); cur, n = [], 0
        while w > limit:
            words = p.split(); out.append(" ".join(words[:limit])); p = " ".join(words[limit:]); w = len(p.split())
        cur.append(p); n += w
    if cur: out.append("\n\n".join(cur))
    return out

def norm(s):
    """Compare quotes to text on words only: drop HTML tags, markdown emphasis, table leaders and LaTeX
    (\\frac{7}{8} -> 7/8), so a faithful quote from a table cell or a printed fraction still matches."""
    s = re.sub(r"\\frac\{(\d+)\}\{(\d+)\}", r"\1/\2", s)
    s = re.sub(r"<[^>]+>|[*_`$\\]|\.{2,}|\u2026", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()

def parse_json(s, chunk):
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s.strip())
    i, j = s.find("["), s.rfind("]")
    if i < 0 or j < 0: return None
    try:
        arr = json.loads(s[i:j + 1])
    except json.JSONDecodeError:
        try: arr = json.loads(re.sub(r",\s*([\]}])", r"\1", s[i:j + 1]))
        except json.JSONDecodeError: return None
    nc = norm(chunk); out = []
    for m in arr if isinstance(arr, list) else []:
        if not isinstance(m, dict) or not m.get("quote"): continue
        k = str(m.get("kind", "")).upper()
        cc = m.get("cause_class") or []
        if isinstance(cc, str): cc = [cc]
        rec = {f: str(m.get(f, ""))[:400] for f in ("quote", "what", "place", "period", "quantity", "speaker", "cause_quote")}
        rec["kind"] = k if k in KINDS else "OTHER"
        rec["cause_class"] = [c.upper() for c in cc if str(c).upper() in CAUSES]
        st = str(m.get("shock_type", "")).upper(); rec["shock_type"] = st if st in SHOCK_TYPES else ""
        rec["quote_found"] = norm(rec["quote"]) in nc
        rec["cause_found"] = (norm(rec["cause_quote"]) in nc) if rec["cause_quote"] else None
        out.append(rec)
    return out

def ask(base, model, chunk, tries=3):
    body = {"model": model, "temperature": 0, "max_tokens": 8000,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": chunk}],
            "chat_template_kwargs": {"enable_thinking": False}}
    err = None
    for k in range(tries):
        try:
            req = urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            got = parse_json(r["choices"][0]["message"]["content"], chunk)
            if got is not None: return got, None
            err = "unparsable"
        except Exception as e:
            err = str(e)[:200]; time.sleep(5 * (k + 1))
    return [], err

def extract_chunk(base, model, c, depth=0):
    got, err = ask(base, model, c)
    if err == "unparsable" and depth < 2 and len(c.split()) > 150:
        words = c.split(); h = len(words) // 2; out, errs = [], []
        for half in (" ".join(words[:h]), " ".join(words[h:])):
            g, e = extract_chunk(base, model, half, depth + 1); out += g; errs += e
        return out, errs
    return got, ([err] if err else [])

def one(base, model, art):
    t0 = time.time(); cs = chunks(art["text"]); recs, errors = [], []
    for i, c in enumerate(cs):
        got, errs = extract_chunk(base, model, c)
        for r in got: r["chunk"] = i
        recs += got; errors += [{"chunk": i, "error": e} for e in errs]
    return {"id": art["id"], "issue": art.get("issue"), "records": recs, "chunks": len(cs), "words": art.get("words"),
            "seconds": round(time.time() - t0, 1), "errors": errors}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", required=True); ap.add_argument("--model", required=True)
    ap.add_argument("--in", dest="inp", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--parallel", type=int, default=32)
    a = ap.parse_args()
    arts = [json.loads(l) for l in open(a.inp)]
    done = set()
    try: done = {json.loads(l)["id"] for l in open(a.out)}
    except FileNotFoundError: pass
    todo = [x for x in arts if x["id"] not in done]
    print(f"[obs] {len(todo)} articles to do ({len(done)} already done)", flush=True)
    t0 = time.time(); n = 0
    with open(a.out, "a") as out, cf.ThreadPoolExecutor(a.parallel) as ex:
        for res in ex.map(lambda x: one(a.base_url, a.model, x), todo):
            out.write(json.dumps(res, ensure_ascii=False) + "\n"); out.flush(); n += 1
            nf = sum(1 for r in res["records"] if not r["quote_found"])
            print(f"[obs] {n}/{len(todo)} {res['id'][:50]} chunks={res['chunks']} records={len(res['records'])} "
                  f"quote_not_found={nf} errors={len(res['errors'])} {res['seconds']}s elapsed {time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
