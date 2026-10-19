#!/usr/bin/env python3
"""
Observation extraction, prompt v3, for the climate-history framework (see INVENTORY.md, TEST_DESIGN.md).
From company and district reports in The Tropical Agriculturist, extract WEATHER, OUTPUT, SHOCK, EXTRACTION and
PRACTICE records, each with one or more verbatim evidence quotes, plus article-level facts (report type,
company, country, reporting period). v2 is kept in retired/extract_observations_v2.py (md5 59d5b622).

v3 changes, from the adversarial review of the v2 pilot (review/sol_review_pilot_v2.md):
- actual / estimate / previous quantities in separate fields; basis (harvested, manufactured, sold, forecast);
  status (realized, planned, estimated); prices and sales are never OUTPUT
- a numerical actual-below-estimate or below-previous comparison is a CROP shock even without a keyword
- attribution strength for causes (explicit, contextual, conjectural); hedges kept
- pest/disease effect affirmed / denied / unstated; reserves and possible losses are not realized losses
- weather stated as a cause also gets its own WEATHER record, linked by `event`
- PRACTICE records (finer plucking, pruning, resting fields, manuring policy) whether or not a shortfall follows
- company, estate, district kept apart; reprint source kept apart from speaker
- each chunk is sent with the article's title, issue and chunk position
- quote check: empty quotes fail, matches need token boundaries, fractions and middle dots normalised

Output: one line per article {id, issue, prompt_version, doc, records, chunks, words, seconds, errors}. Resumable.
Usage: extract_observations.py --base-url URL --model NAME --in obs_input.jsonl --out obs.jsonl [--parallel 32]
"""
import argparse, json, re, time, urllib.request, concurrent.futures as cf
PROMPT_VERSION = "v3"
CHUNK_WORDS = 2000
TABLE_CHUNK_WORDS = 900
KINDS = ["WEATHER", "OUTPUT", "SHOCK", "EXTRACTION", "PRACTICE"]
SHOCK_TYPES = ["CROP", "DAMAGE", "PEST_DISEASE", "HEALTH", "LABOUR", "FOOD", "PRICE"]
CAUSES = ["WEATHER", "DISEASE_PEST", "LABOUR", "MANAGEMENT", "MARKET", "POLICY", "OTHER"]
ENUMS = {
    "status": ["REALIZED", "PLANNED", "ESTIMATED"],
    "basis": ["HARVESTED", "MANUFACTURED", "SOLD", "FORECAST", "UNCLEAR"],
    "attribution": ["EXPLICIT", "CONTEXTUAL", "CONJECTURAL"],
    "effect": ["AFFIRMED", "DENIED", "UNSTATED"],
    "weather_type": ["RAIN_AMOUNT", "DROUGHT", "WET", "FLOOD", "WIND", "TEMPERATURE", "MONSOON", "GENERAL"],
    "weather_effect": ["GOOD", "BAD", "MIXED", "UNSTATED"],
    "extraction_type": ["ACREAGE_STOCK", "LAND_CHANGE", "FOREST", "FUEL", "MANURE", "LABOUR", "RICE"],
    "practice_type": ["FINER_PLUCKING", "COARSE_PLUCKING", "PRUNING", "RESTING", "MANURING", "CULTIVATION", "OTHER"],
}
REPORT_TYPES = ["ANNUAL_REPORT", "MEETING", "PROSPECTUS", "DISTRICT_REPORT", "NEWS", "OTHER"]
TEXT_FIELDS = ("what", "company", "estate", "district", "place", "period", "crop", "actual", "estimate", "previous",
               "unit", "quantity", "speaker", "source", "cause_quote")

SYSTEM = """You read company reports and district planting reports printed in The Tropical Agriculturist (Colombo), a
plantation journal, 1881-1945. The text is OCR of old print. Each chunk begins with a line giving the article title,
issue and chunk position. Return ONE JSON object: {"doc": {...}, "records": [...]}.

"doc" describes the article:
  "report_type": ANNUAL_REPORT (a company's report to shareholders), MEETING (a shareholders' meeting), PROSPECTUS
                 (a new company or flotation), DISTRICT_REPORT (a correspondent's planting report or notes), NEWS, OTHER
  "company": the company's name as printed, else ""
  "country": where the estates or events are (Ceylon, India, Java, ...), else ""
  "reporting_period": the period the report covers, as printed ("year ending 30th April, 1897"), else ""

"records": one object per distinct claim, with these fields (use "" when a field does not apply):
  "kind":        WEATHER, OUTPUT, SHOCK, EXTRACTION or PRACTICE
  "quotes":      a list of 1-3 passages of the text that make the claim, each COPIED EXACTLY from the text, each a
                 sentence or less (at most 300 characters). Use more than one when the outcome and its cause, or a
                 table row and its column heading, are in different places. Never join passages with "..." and
                 never repair the OCR.
  "what":        a plain-English summary in at most 15 words, keeping hedges ("it seems", "probably")
  "event":       an integer; records about the same event (a shortfall, its weather, its output figure) share it
  "company", "estate", "district", "place": as printed. "estate" only for a named estate; "district" for a planting
                 district; "place" for other geography. Never put the company's name or "the estates" in estate/place.
  "period":      the time the claim refers to, as printed
  "status":      REALIZED (it happened), PLANNED (proposed or intended), ESTIMATED (a forecast or estimate)
  "speaker":     who makes the claim, as printed ("the Directors", "the Chairman", "our correspondent")
  "source":      a publication the passage is reprinted from, if the text names one ("Englishman", "Madras Mail")
Kind-specific fields:
  OUTPUT      a crop or yield actually stated for a period: "crop" (tea, coffee, cocoa, rubber, ...), "actual",
              "estimate", "previous" (numbers as printed, each in its own field; "" if not given), "unit" ("lb made
              tea", "lb per acre", "bushels"), "basis": HARVESTED, MANUFACTURED, SOLD, FORECAST or UNCLEAR. Quantities
              sold, sales proceeds and selling prices are NOT OUTPUT; a forecast for the coming season is OUTPUT with
              basis FORECAST and status ESTIMATED. If a crop is split into parts (two estates, local sales), record the
              total as printed and do not present one part as the whole.
  SHOCK       a harm or setback that actually happened, with "shock_type":
                CROP  crop or yield below the estimate or the previous period. A numerical comparison counts even with no
                      word like "shortfall" ("75,000 lb. only being made against an estimate of 100,000 lb.", "520 lb.
                      per acre, against 602 lb."). Also emit the OUTPUT record for the same event.
                DAMAGE damage to crops, land, roads or buildings that occurred (a threat is not damage)
                PEST_DISEASE a pest or disease attack; set "effect": AFFIRMED (loss stated), DENIED (text says no loss),
                      UNSTATED
                HEALTH sickness or deaths among labourers or local people
                LABOUR labour shortage, desertion, or a written-off advance (a reserve "against" possible loss is NOT a loss)
                FOOD  food scarcity or dear rice
                PRICE a fall in prices or a worse exchange stated against an earlier period
              "cause_quote": the words giving the cause, copied exactly, else ""
              "cause_class": a list from WEATHER, DISEASE_PEST, LABOUR, MANAGEMENT, MARKET, POLICY, OTHER ([] if no cause)
              "attribution": EXPLICIT (the text says X caused it), CONTEXTUAL (X is offered as mitigation or context:
                      "in view of the unfavourable weather this may be considered satisfactory"), CONJECTURAL (the writer
                      guesses: "it must be that", "it seems")
              Do not attach a cause that the text does not connect to this setback.
  WEATHER     weather experienced in a stated period or place, including weather given as the cause of a shock (then
              share its "event"): "weather_type": RAIN_AMOUNT, DROUGHT, WET, FLOOD, WIND, TEMPERATURE, MONSOON or GENERAL;
              "quantity" (rain amount with unit, as printed); "weather_effect": GOOD, BAD, MIXED or UNSTATED.
              NOT a district's usual climate, and NOT forecasts.
  EXTRACTION  resource use or land: "extraction_type": ACREAGE_STOCK (acres in bearing, under a crop, forest, waste),
              LAND_CHANGE (acres opened, planted, abandoned, bought, sold, converted), FOREST (forest or jungle felled or
              burnt), FUEL (firewood or fuel used, bought or planted), MANURE (manure or fertiliser applied or bought, and
              which), LABOUR (labour force size, recruitment, immigration), RICE (rice bought or issued to labourers);
              "quantity" with unit. NOT sales, prices, or money spent on buildings and machinery.
  PRACTICE    an estate practice that can change the crop, whether or not a shortfall follows: "practice_type":
              FINER_PLUCKING, COARSE_PLUCKING, PRUNING, RESTING, MANURING, CULTIVATION, OTHER.
Rules: one record per distinct claim; copy quotes exactly; do not infer; read table rows with their column headings;
if there are no claims, return {"doc": {...}, "records": []}. Answer with the JSON object only, no commentary."""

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

FRACTIONS = {"½": " 1/2", "¼": " 1/4", "¾": " 3/4", "⅛": " 1/8", "⅜": " 3/8", "⅝": " 5/8", "⅞": " 7/8", "⅓": " 1/3", "⅔": " 2/3"}

def norm(s):
    """Normalise text and quotes the same way before matching: drop HTML tags, markdown emphasis, table leaders and
    LaTeX; join words hyphenated across lines; \\frac{7}{8}, ⅞ -> 7/8; middle dot -> full stop."""
    s = re.sub(r"\\frac\{\s*(\d+)\s*\}\{\s*(\d+)\s*\}", r" \1/\2", s)
    for k, v in FRACTIONS.items(): s = s.replace(k, v)
    s = s.replace("·", ".").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"<[^>]+>|[*_`$\\]|\.{2,}|\u2026", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()

def found(q, normed_text):
    """True if the normalised quote occurs in the normalised text at token boundaries ("10" must not match "110").
    An empty or punctuation-only quote never matches."""
    nq = norm(q)
    if not re.search(r"[0-9a-z]", nq): return False
    return re.search(r"(?<![0-9a-z])" + re.escape(nq) + r"(?![0-9a-z])", normed_text) is not None

def enum(v, allowed):
    v = str(v or "").upper().strip()
    return v if v in allowed else ""

def parse_json(s, chunk):
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s.strip())
    i, j = s.find("{"), s.rfind("}")
    if i < 0 or j < 0: return None
    try:
        obj = json.loads(s[i:j + 1])
    except json.JSONDecodeError:
        try: obj = json.loads(re.sub(r",\s*([\]}])", r"\1", s[i:j + 1]))
        except json.JSONDecodeError: return None
    if not isinstance(obj, dict): return None
    nt = norm(chunk)
    d = obj.get("doc") if isinstance(obj.get("doc"), dict) else {}
    doc = {"report_type": enum(d.get("report_type"), REPORT_TYPES)}
    doc.update({f: str(d.get(f, "") or "")[:200] for f in ("company", "country", "reporting_period")})
    recs = []
    for m in obj.get("records") or []:
        if not isinstance(m, dict): continue
        qs = m.get("quotes") or ([m["quote"]] if m.get("quote") else [])
        if isinstance(qs, str): qs = [qs]
        qs = [str(q)[:400] for q in qs if str(q).strip()][:3]
        if not qs: continue
        rec = {"kind": enum(m.get("kind"), KINDS) or "OTHER", "quotes": qs}
        if rec["kind"] == "OTHER":                  # kind missing or invalid: infer it from the type field the model filled
            for f, k in (("shock_type", "SHOCK"), ("weather_type", "WEATHER"), ("extraction_type", "EXTRACTION"),
                         ("practice_type", "PRACTICE"), ("basis", "OUTPUT")):
                if m.get(f): rec["kind"] = k; rec["kind_inferred"] = True; break
        rec.update({f: str(m.get(f, "") or "")[:400] for f in TEXT_FIELDS})
        try: rec["event"] = int(m.get("event"))
        except (TypeError, ValueError): rec["event"] = None
        for f, allowed in ENUMS.items(): rec[f] = enum(m.get(f), allowed)
        rec["shock_type"] = enum(m.get("shock_type"), SHOCK_TYPES)
        cc = m.get("cause_class") or []
        if isinstance(cc, str): cc = [cc]
        rec["cause_class"] = [c for c in (enum(x, CAUSES) for x in cc) if c]
        rec["quotes_found"] = [found(q, nt) for q in qs]
        rec["quote_found"] = all(rec["quotes_found"])
        rec["cause_found"] = found(rec["cause_quote"], nt) if rec["cause_quote"] else None
        flags = []                                  # known v3 residuals (regression checks), flagged, never silently fixed
        jq = " ".join(qs)
        if rec["kind"] == "SHOCK" and re.search(r"\breserve\b|\bagainst (?:possible )?loss", jq, re.I): flags.append("reserve_not_loss?")
        if rec["kind"] == "OUTPUT" and re.search(r"\d\s*d\b|cents|per (?:lb|pound)|\bprice", rec["actual"] + " " + rec["unit"], re.I):
            flags.append("price_not_output?")
        if rec["kind"] == "OUTPUT" and re.search(r"\bprice|\baverage \(", jq, re.I) and not rec["actual"]: flags.append("price_not_output?")
        rec["flags"] = flags
        recs.append(rec)
    return {"doc": doc, "records": recs}

def ask(base, model, header, chunk, tries=3):
    body = {"model": model, "temperature": 0, "max_tokens": 10000,
            "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": header + "\n\n" + chunk}],
            "chat_template_kwargs": {"enable_thinking": False}}
    err = None
    for k in range(tries):
        try:
            req = urllib.request.Request(base + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
            r = json.load(urllib.request.urlopen(req, timeout=900))
            raw = r["choices"][0]["message"]["content"]
            got = parse_json(raw, chunk)
            if got is not None:
                got["raw"] = raw                    # kept so parse fixes can be re-applied without the GPU
                return got, None
            err = "unparsable"
        except Exception as e:
            err = str(e)[:200]; time.sleep(5 * (k + 1))
    return None, err

def extract_chunk(base, model, header, c, depth=0):
    got, err = ask(base, model, header, c)
    if err == "unparsable" and depth < 2 and len(c.split()) > 150:
        words = c.split(); h = len(words) // 2; docs, recs, errs, raws = [], [], [], []
        for half in (" ".join(words[:h]), " ".join(words[h:])):
            g, e = extract_chunk(base, model, header + " (part)", half, depth + 1)
            if g: docs.append(g["doc"]); recs += g["records"]; raws.append(g.get("raw", ""))
            errs += e
        return ({"doc": docs[0], "records": recs, "raw": "\n\n".join(raws)} if docs else None), errs
    return got, ([err] if err else [])

def one(base, model, art):
    t0 = time.time(); cs = chunks(art["text"]); recs, errors, docs, raws = [], [], [], []
    for i, c in enumerate(cs):
        header = f"Article: {art.get('title', '')} | Issue: {art.get('issue', '')} | Chunk {i + 1} of {len(cs)}"
        got, errs = extract_chunk(base, model, header, c)
        if got:
            docs.append(got["doc"]); raws.append(got.get("raw", ""))
            for r in got["records"]:
                r["chunk"] = i
                if r["event"] is not None: r["event"] = f"{i}.{r['event']}"
            recs += got["records"]
        errors += [{"chunk": i, "error": e} for e in errs]
    doc = docs[0] if docs else {}
    return {"id": art["id"], "issue": art.get("issue"), "prompt_version": PROMPT_VERSION, "doc": doc, "records": recs,
            "chunks": len(cs), "words": art.get("words"), "seconds": round(time.time() - t0, 1), "errors": errors,
            "raw": raws}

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
    print(f"[obs] prompt {PROMPT_VERSION}: {len(todo)} articles to do ({len(done)} already done)", flush=True)
    t0 = time.time(); n = 0
    with open(a.out, "a") as out, cf.ThreadPoolExecutor(a.parallel) as ex:
        for res in ex.map(lambda x: one(a.base_url, a.model, x), todo):
            out.write(json.dumps(res, ensure_ascii=False) + "\n"); out.flush(); n += 1
            nf = sum(1 for r in res["records"] if not r["quote_found"])
            print(f"[obs] {n}/{len(todo)} {res['id'][:50]} type={res['doc'].get('report_type', '')} chunks={res['chunks']} "
                  f"records={len(res['records'])} quote_not_found={nf} errors={len(res['errors'])} {res['seconds']}s "
                  f"elapsed {time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
