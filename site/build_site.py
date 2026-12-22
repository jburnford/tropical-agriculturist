#!/usr/bin/env python3
"""Build the reading edition of The Tropical Agriculturist: a static site, one page per article with the
Internet Archive scan beside the text, after https://jimclifford.ca/the_economist/.

    python3 site/build_site.py                      # whole corpus -> ~/ta_site/the_tropical_agriculturist
    python3 site/build_site.py --years 1892 1930    # a few years, for a quick look
    npx -y pagefind --site ~/ta_site/the_tropical_agriculturist \
        --output-path ~/ta_site/the_tropical_agriculturist_search/pagefind      # the search index

Reads articles/articles.jsonl (canonical records), articles/pages.tsv and output_v6/*/*/*.md (to find where
each page turn falls inside an article's text). Writes only the built site; nothing in the repo changes.
"""
import argparse, collections, csv, datetime, gzip, html, json, multiprocessing, pathlib, re, shutil, sys

from markdown_it import MarkdownIt

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = "The Tropical Agriculturist"
SITE = "The Tropical Agriculturist: a reading edition"
ORIGIN = "https://jimclifford.ca"
REPO = "https://github.com/jburnford/tropical-agriculturist"
MONTHS = "January February March April May June July August September October November December".split()
COMMENT = re.compile(r"<!--.*?-->", re.S)          # as in articles/assemble.py
esc = html.escape

# ---------------------------------------------------------------- names and titles
SMALL = set("a an and as at but by for in of on or the to with from per v vs de la le du van von &c".split())
ROMAN = re.compile(r"(?=[IVXLC]{2,}$)X{0,3}(IX|IV|V?I{0,3})$")
KEEP_DOT = {"ltd", "co", "etc", "&c", "esq", "jr", "sr", "no", "st", "bros"}


def nice(t):
    """A printed heading as a readable title: markdown stripped, ALL CAPS set in title case, final stop dropped."""
    t = re.sub(r"<[^>]+>", "", t or "")
    t = re.sub(r"[*_#`]+", "", t)
    t = re.sub(r"\s+", " ", t).strip(" \u2014-:\\,")
    if not t:
        return "(untitled)"
    letters = [c for c in t if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.8 and len(letters) > 3:
        out = []
        for i, w in enumerate(t.split(" ")):
            core = w.strip("()[]\"'\u201c\u201d\u2018\u2019.,;:!?")
            if ROMAN.match(core) or re.fullmatch(r"([A-Z]\.){2,}", w.rstrip(",;:")):
                out.append(w)
            elif i and core.lower() in SMALL:
                out.append(w.lower())
            else:
                out.append(re.sub(r"[A-Za-z\u00c0-\u024f]+('[A-Za-z]+)?",
                                  lambda m: m.group(0)[0].upper() + m.group(0)[1:].lower(), w))
        t = " ".join(out)
        t = re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), t)
    last = t.rstrip(".").rsplit(" ", 1)[-1].lower()
    if t.endswith(".") and not t.endswith("..") and last not in KEEP_DOT and len(last) > 1 \
            and not re.search(r"\.[A-Za-z]$", t[:-1]):
        t = t[:-1]
    return t


def slugify(t, n=60):
    s = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
    words = [w for w in s.split("-") if w not in ("the", "a", "an")] or ["untitled"]
    s = "-".join(words)
    return s[:n].rstrip("-") or "untitled"


def issue_key(issue):
    return issue.replace("/", "_")


def issue_months(issue):
    """'1892-12' -> (1892, [12]); '1906-01/06' -> (1906, [1..6])."""
    m = re.fullmatch(r"(\d{4})-(\d\d)(?:/(\d\d))?", issue)
    if not m:
        return None
    a, b = int(m.group(2)), int(m.group(3) or m.group(2))
    return int(m.group(1)), list(range(a, b + 1))


def issue_date(issue):
    ym = issue_months(issue)
    if not ym:
        return issue
    y, ms = ym
    return f"{MONTHS[ms[0]-1]} {y}" if len(ms) == 1 else f"{MONTHS[ms[0]-1]}\u2013{MONTHS[ms[-1]-1]} {y}"


def span(a, b):
    return str(a) if a == b else f"{a}\u2013{b}"


# ---------------------------------------------------------------- page chrome
def page(base, title, body, scripts=(), head=""):
    b = base
    js = "".join(f'<script src="{s}"></script>' for s in scripts)
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · {SITE}</title>
<link rel="preload" href="{b}/assets/fonts/AtkinsonHyperlegibleNext-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{b}/assets/site.css">{head}
<script>(function(){{var s=null;try{{s=localStorage.getItem('tube-mode')}}catch(e){{}}if(s==='dark'||(!s&&matchMedia('(prefers-color-scheme: dark)').matches))document.documentElement.classList.add('dark')}})();</script>
</head><body>
<header class="site"><a class="brand" href="{b}/"><i aria-hidden="true"></i><span>{SITE}
<small>Colombo, 1881–1945</small></span></a>
<nav aria-label="Site"><a href="{b}/">Issues</a><a href="{b}/search.html">Search</a><a href="{b}/commodities.html">Commodities</a>
<a href="{b}/places.html">Places</a><a href="{b}/about.html">About</a><a href="https://jimclifford.ca/">jimclifford.ca</a>
<button class="mode" id="mode" type="button" aria-pressed="false">Dark mode</button></nav></header>
{body}
<script src="{b}/assets/mode.js"></script>{js}
</body></html>
"""


# ---------------------------------------------------------------- article text -> HTML
MD = MarkdownIt("commonmark", {"html": True}).enable("table")
ALLOWED = set("p br b strong i em sup sub u table thead tbody tr td th caption ul ol li blockquote hr h3 h4 del "
              "code pre span div".split())
BALANCE = ["b", "strong", "i", "em", "u", "sup", "sub", "del", "td", "th", "tr", "tbody", "thead", "table"]
TAG = re.compile(r"<(/?)([a-zA-Z][a-zA-Z0-9]*)((?:\s+[^<>]*)?)\s*(/?)>")
MARK = re.compile("\ue000(\\d+)\ue001")
HEAD = {"h1": "h3", "h2": "h3", "h3": "h3", "h4": "h4", "h5": "h4", "h6": "h4"}


def math_sub(m):
    t = m.group(1).strip()
    t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"<sup>\1</sup>&frasl;<sub>\2</sub>", t)
    t = re.sub(r"\^\{([^{}]*)\}|\^(\w)", lambda k: f"<sup>{k.group(1) or k.group(2)}</sup>", t)
    t = re.sub(r"_\{([^{}]*)\}|_(\w)", lambda k: f"<sub>{k.group(1) or k.group(2)}</sub>", t)
    t = t.replace("\\times", "×").replace("\\cdot", "·").replace("\\%", "%").replace("\\pm", "±") \
         .replace("\\circ", "°").replace("\\,", " ").replace("\\ ", " ").replace("\\&", "&amp;")
    t = re.sub(r"\\(?:text|mathrm|mathbf|mathit)\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\[a-zA-Z]+", "", t)
    return t.replace("{", "").replace("}", "")


def sanitize(h):
    """Keep the OCR's own structural tags (tables, italics, sub/superscripts); drop everything else."""
    def fix(m):
        close, name, attrs = m.group(1), m.group(2).lower(), m.group(3)
        name = HEAD.get(name, name)
        if name == "img":
            return '<span class="small">[illustration: see the scan]</span>'
        if name not in ALLOWED or name in ("span", "div"):
            return ""
        if close:
            return f"</{name}>"
        keep = "".join(f' {k.lower()}="{v}"' for k, v in re.findall(r'\b(colspan|rowspan)\s*=\s*"?(\d{1,3})', attrs, re.I))
        return f"<{name}{keep}>"
    h = TAG.sub(fix, h)
    h = h.replace("<table>", '<div class="tbl"><table>').replace("</table>", "</table></div>")
    return h


def balance(h):
    """OCR sometimes leaves a tag open; close it at the end of the article so it cannot reach the page furniture."""
    tail = ""
    for t in BALANCE:
        d = len(re.findall(f"<{t}[ >]", h)) - h.count(f"</{t}>")
        if d > 0:
            tail += f"</{t}>" * min(d, 20) + ("</div>" * min(d, 20) if t == "table" else "")
    return h + tail


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def drop_title_lines(text, title):
    """The printed title opens the text; where it stands on lines of its own, the page's <h1> replaces it."""
    want = norm(title)
    if not want:
        return text
    lines = text.split("\n")
    i = 0
    while i < len(lines) and i < 6:
        ln = lines[i].strip()
        if not ln:
            i += 1
            continue
        if "\ue000" in ln:
            break
        bare = norm(re.sub(r"<[^>]+>", "", ln))
        headish = ln.startswith("#") or (ln.startswith("**") and ln.rstrip(" .").endswith("**")) or ln.isupper()
        if bare and headish and bare in want and len(bare) >= min(4, len(want)):
            want = want.replace(bare, "", 1)
            lines[i] = ""
            i += 1
            continue
        break
    return "\n".join(lines)


def render(rec, pieces, folio):
    """pieces: [(scan_page, markdown)] in reading order. Returns (html, pages that carry a marker)."""
    out = pieces[0][1]
    for (pg, txt) in pieces[1:]:
        if pg == pieces[0][0] and len(pieces) == 1:
            continue
        tok = f"\ue000{pg}\ue001"
        prev = out.rstrip()
        runs_on = (prev[-1:].islower() or prev[-1:] in ",;-") and txt[:1].isalpha() or txt[:1].islower()
        if runs_on and not prev.endswith(">") and not txt.startswith("<"):
            out = prev + (" " if not prev.endswith("-") else "") + tok + txt
        else:
            out = prev + "\n\n" + tok + "\n\n" + txt
    out = drop_title_lines(out, rec["title"])
    out = re.sub(r"<math[^>]*>(.*?)</math>", math_sub, out, flags=re.S)
    out = re.sub(r"!\[[^\]]*\]\([^)]*\)", '<span class="small">[illustration: see the scan]</span>', out)
    h = balance(sanitize(MD.render(out)))

    def mark(m):
        n = int(m.group(1))
        f = folio.get(n)
        lab = f"scan {n+1}" + (f" · p. {esc(f)}" if f else "")
        return f'<span class="pgmark" data-page="{n}" data-pagefind-ignore title="Show this scan page">{lab}</span>'
    return MARK.sub(mark, h)


# ---------------------------------------------------------------- workers
G = {}


def build_doc(doc):
    """Write every article page of one scanned volume."""
    base, out = G["base"], G["out"]
    recs = G["by_doc"][doc]
    folio = G["folio"][doc]
    maxpage = G["maxpage"][doc]
    try:
        md = next((ROOT / "output_v6" / doc).glob("*/*.md")).read_text(encoding="utf-8", errors="replace")
    except StopIteration:
        md = None
    nomark = 0
    for r in recs:
        pieces = None
        if md is not None:
            pieces = [(pg, COMMENT.sub("", md[s:e]).strip()) for pg, s, e in r["segments"]]
            pieces = [p for p in pieces if p[1]]
            if "\n\n".join(p[1] for p in pieces) != r["text"]:
                pieces = None
        if not pieces:
            nomark += 1
            pieces = [(r["pages"][0]["page"], r["text"])]
        body = render(r, pieces, folio)
        u = r["_u"]
        scans = [p["page"] for p in r["pages"]]
        first, last = min(scans), max(scans)
        fols = [p["folio"] for p in r["pages"] if p["folio"]]
        pp = ""
        if fols:
            pp = "p. " + esc(fols[0]) if fols[0] == fols[-1] else f"pp. {esc(fols[0])}\u2013{esc(fols[-1])}"
        title, sec, date = u["title"], u["section"], u["date"]
        iurl = f'{base}/issues/{u["ikey"]}.html'
        year = r["issue"][:4]
        where = " · ".join(x for x in [("Supplement" if r["part"] == "supplement" else ""), esc(sec), pp] if x)
        printed = {str(n): folio[n] for n in range(max(0, first - 2), min(maxpage, last + 3) + 1) if folio.get(n)}
        url = f'{ORIGIN}{base}/a/{u["ikey"]}/{u["file"]}'
        cite = f"\u2018{esc(title)}\u2019, <i>{NAME}</i>, vol. {r['volume']} ({date})" + (f", {pp}" if pp else "") + f". {url}"
        dl = [f'<dt>Issue</dt><dd><a href="{iurl}">{date}</a>, vol. {r["volume"]}'
              + (" (Supplement)" if r["part"] == "supplement" else "") + "</dd>"]
        if sec:
            dl.append(f"<dt>Section</dt><dd>{esc(sec)}</dd>")
        if r.get("byline"):
            dl.append(f"<dt>Byline</dt><dd>{esc(nice(r['byline']))}</dd>")
        dl.append(f"<dt>As printed</dt><dd>{esc(re.sub(r'[*#]+', '', r['title']).strip())}</dd>")
        dl.append(f"<dt>Pages</dt><dd>scan {span(first+1, last+1)}" + (f" · printed {pp}" if pp else "")
                  + f" · {r['words']:,} words</dd>")
        for kind, head in (("commodity", "Commodities"), ("place", "Places")):
            ts = G["tags"].get(r["id"], {}).get(kind)
            if ts:
                chips = [f'<a href="{base}/{kind}/{slug}.html">{esc(lab)} <span>{n}</span></a>' for slug, lab, n in ts]
                more = (f'<details class="more"><summary>+{len(chips) - 12} more</summary>{"".join(chips[12:])}</details>'
                        if len(chips) > 14 else "".join(chips[12:]))
                dl.append(f'<dt>{head}</dt><dd class="tags">{"".join(chips[:12])}{more}</dd>')
        dl.append(f'<dt>Cite as</dt><dd><div class="cite">{cite}</div></dd>')
        dl.append(f'<dt>Source</dt><dd><a href="https://archive.org/details/{r["ia_id"]}/page/n{first}/mode/1up">Internet Archive scan</a> · '
                  f'OCR: Chandra 2, <a href="{REPO}">tropical-agriculturist</a> · text not corrected by hand</dd>')
        prev = f'← <a href="{base}/a/{u["prev"][0]}">{esc(u["prev"][1])}</a>' if u["prev"] else ""
        nxt = f'<a href="{base}/a/{u["next"][0]}">{esc(u["next"][1])}</a> →' if u["next"] else ""
        filt = f'<span hidden data-pagefind-filter="year">{year}</span>'
        if sec:
            filt = f'<span hidden data-pagefind-filter="section">{esc(sec)}</span>' + filt
        doc_html = f"""<div class="reader">
{filt}
<span hidden data-pagefind-meta="date">{date}{' · ' + pp if pp else ''}</span>
<article class="text" data-pagefind-body data-pagefind-sort="date:{r['issue'][:7]}">
<p class="meta" data-pagefind-ignore><a href="{iurl}">{date}</a>{' · ' + where if where else ''}</p>
<h1>{esc(title)}</h1>
{body}
<dl class="details" data-pagefind-ignore>
{chr(10).join(dl)}
</dl>
<div class="pager" data-pagefind-ignore><span>{prev}</span>
<span>{nxt}</span></div>
</article>
<aside class="scan" aria-label="Scan of the printed page" data-ia="{esc(r['ia_id'])}" data-first="{first}" data-last="{last}" data-max="{maxpage}"
 data-printed="{esc(json.dumps(printed))}">
<div class="bar"><button class="prev" title="Previous page (←)" aria-label="Previous scan page">◀</button><span class="label" aria-live="polite"></span>
<button class="next" title="Next page (→)" aria-label="Next scan page">▶</button><button class="zoom" title="Zoom" aria-label="Zoom the scan" aria-pressed="false">⤢</button>
<span class="busy">loading…</span>
<a class="ia" target="_blank" rel="noopener">Open at the Internet Archive ↗</a></div>
<div class="view"><img loading="eager" alt=""></div>
</aside>
</div>"""
        p = out / "a" / u["ikey"] / u["file"]
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(page(base, title, doc_html, [f"{base}/assets/article.js"]), encoding="utf-8")
    return doc, len(recs), nomark


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(pathlib.Path.home() / "ta_site/the_tropical_agriculturist"))
    ap.add_argument("--base", default="/the_tropical_agriculturist", help="URL path the site is served at")
    ap.add_argument("--years", nargs="*", type=int, help="build only these years (calendar still lists them only)")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    out, base = pathlib.Path(a.out), a.base.rstrip("/")
    search = base + "_search"

    folio, maxpage = collections.defaultdict(dict), collections.Counter()
    with open(ROOT / "articles/pages.tsv", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            n = int(r["page"])
            maxpage[r["doc"]] = max(maxpage[r["doc"]], n)
            if r["folio"]:
                folio[r["doc"]][n] = r["folio"]

    issues = collections.OrderedDict()               # issue -> [records], file order = reading order
    for line in open(ROOT / "articles/articles.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if not r["canonical"]:
            continue
        if a.years and int(r["issue"][:4]) not in a.years:
            continue
        issues.setdefault(r["issue"], []).append(r)
    order = sorted(issues, key=lambda k: (k[:7], k))
    flat = []
    for k in order:
        seen = collections.Counter()
        ik = issue_key(k)
        for r in issues[k]:
            title = nice(r["title"])
            p0 = r["pages"][0]
            f = re.sub(r"[^a-z0-9]", "", (p0["folio"] or "").lower())
            stem = (f"p{f}" if f else f"s{p0['page']+1}") + "-" + slugify(title)
            seen[stem] += 1
            if seen[stem] > 1:
                stem += f"-{seen[stem]}"
            r["_u"] = {"ikey": ik, "file": stem + ".html", "title": title, "section": nice(r["section"]) if r["section"] else "",
                       "date": issue_date(k), "prev": None, "next": None}
            flat.append(r)
    for i, r in enumerate(flat):
        if i:
            p = flat[i - 1]["_u"]
            r["_u"]["prev"] = (f'{p["ikey"]}/{p["file"]}', p["title"])
        if i + 1 < len(flat):
            n = flat[i + 1]["_u"]
            r["_u"]["next"] = (f'{n["ikey"]}/{n["file"]}', n["title"])
    by_doc = collections.defaultdict(list)
    for r in flat:
        by_doc[r["doc"]].append(r)
    n_art, n_iss = len(flat), len(order)
    words = sum(r["words"] for r in flat)
    print(f"{n_iss} issues, {n_art} articles, {words:,} words", flush=True)

    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "site/assets", out / "assets", dirs_exist_ok=True)
    (out / ".nojekyll").write_text("")

    # ---- issue pages
    (out / "issues").mkdir(exist_ok=True)
    for j, k in enumerate(order):
        recs = issues[k]
        r0 = recs[0]
        scans = [p["page"] for r in recs for p in r["pages"]]
        toc, cur = [], None
        for r in recs:
            u = r["_u"]
            head = ("Supplement" + (": " if u["section"] else "") if r["part"] == "supplement" else "") + u["section"]
            if head != cur:
                if cur is not None:
                    toc.append("</ul>")
                if head:
                    toc.append(f'<h2 class="sec">{esc(head)}</h2>')
                toc.append('<ul class="plain toc">')
                cur = head
            f = r["pages"][0]["folio"]
            by = f' <span class="small">{esc(nice(r["byline"]))}</span>' if r.get("byline") else ""
            label = esc(u["title"]) + (" (printed contents)" if r["kind"] == "contents" else "")
            toc.append(f'<li><span><a href="{base}/a/{u["ikey"]}/{u["file"]}">{label}</a>{by}</span>'
                       f'<span class="pg">{"p. " + esc(f) if f else "scan " + str(r["pages"][0]["page"] + 1)}</span></li>')
        toc.append("</ul>")
        prev = f'← <a href="{issue_key(order[j-1])}.html">{issue_date(order[j-1])}</a>' if j else ""
        nxt = f'<a href="{issue_key(order[j+1])}.html">{issue_date(order[j+1])}</a> →' if j + 1 < len(order) else ""
        body = f"""<main class="page"><p class="meta">Vol. {r0['volume']} · {len(recs)} articles · scan pages {span(min(scans)+1, max(scans)+1)} of
<a href="https://archive.org/details/{r0['ia_id']}/page/n{min(scans)}/mode/1up">the volume at the Internet Archive</a></p>
<h1>{NAME}, {issue_date(k)}</h1>
<div class="toc">{''.join(toc)}</div>
<div class="pager"><span>{prev}</span><span>{nxt}</span></div></main>"""
        (out / "issues" / f"{issue_key(k)}.html").write_text(page(base, f"{NAME}, {issue_date(k)}", body), encoding="utf-8")

    # ---- calendar
    years = collections.defaultdict(list)
    for k in order:
        years[int(k[:4])].append(k)
    cal = []
    for y in range(min(years), max(years) + 1):
        ks = years.get(y, [])
        have = set()
        cells = []
        for k in ks:
            ym = issue_months(k)
            ms = ym[1] if ym else []
            have.update(ms)
            lab = MONTHS[ms[0]-1][:3] if len(ms) == 1 else (f"{MONTHS[ms[0]-1][:3]}\u2013{MONTHS[ms[-1]-1][:3]}" if ms else k)
            cells.append((ms[0] if ms else 0, f'<a href="{base}/issues/{issue_key(k)}.html" title="{issue_date(k)}, {len(issues[k])} articles">{lab}</a>'))
        for m in range(1, 13):
            if m not in have:
                cells.append((m, f'<span class="gap" title="{MONTHS[m-1]} {y}: not in this edition">{MONTHS[m-1][:3]}</span>'))
        cells.sort(key=lambda c: c[0])
        vols = sorted({r["volume"] for k in ks for r in issues[k][:1]})
        vol = f'<p class="small">Vol. {", ".join(map(str, vols))}</p>' if vols else '<p class="small">Not in this edition</p>'
        cal.append(f'<div class="year"><h3>{y}</h3>{vol}<div class="mo">{"".join(c for _, c in cells)}</div></div>')
    first, last = issue_date(order[0]), issue_date(order[-1])
    body = f"""<main class="page"><h1>{SITE}</h1>
<p class="lede"><i>{NAME}</i>, the planters’ and later the Department of Agriculture’s journal published in Colombo,
Ceylon (Sri Lanka), article by article, with each page’s scan beside its text. {n_iss:,} issues ({first} – {last}),
{n_art:,} articles: planting notes, correspondence, market and produce reports, and papers on tea, coffee, cinchona,
rubber, coconuts, cacao, soils and pests. A grey month is one that is not in this edition: the volume was not scanned,
or its issues could not be told apart. A span such as Jan–Jun is a bound half-volume read as one.</p>
<form class="search-box" action="{base}/search.html"><input type="search" name="q" placeholder="Search the text of every article…">
<button>Search</button></form>
<div class="years">{''.join(cal)}</div></main>"""
    (out / "index.html").write_text(page(base, "Issues", body), encoding="utf-8")

    # ---- search, about, 404, README
    body = f"""<main class="page"><h1>Search</h1>
<p class="small">Searches the full text of every article ({n_art:,}), with filters for section and year. Words are
matched as the OCR read them: try other spellings, and read the scan.</p>
<div id="search" data-bundle="{search}/pagefind/" data-base="{base}/"></div>
<noscript><p class="warn">Search needs JavaScript.</p></noscript></main>"""
    (out / "search.html").write_text(page(base, "Search", body,
        [f"{search}/pagefind/pagefind-ui.js", f"{base}/assets/search.js"],
        head=f'\n<link rel="stylesheet" href="{search}/pagefind/pagefind-ui.css">'), encoding="utf-8")

    today = datetime.date.today().isoformat()
    body = f"""<main class="page"><h1>About this edition</h1>
<p><i>{NAME}</i> was started in Colombo in 1881 by A. M. &amp; J. Ferguson of the <i>Ceylon Observer</i> as a monthly
digest for planters, and from the early twentieth century was the journal of the Ceylon Agricultural Society and then of
the Department of Agriculture. This site reads the volumes scanned at the <a href="https://archive.org/">Internet
Archive</a>: {n_iss:,} issues, {first} – {last}, {n_art:,} articles, {words/1e6:.1f} million words. It is an
independent reading edition.</p>
<h2>How the text was made</h2>
<p>Each page was read by Chandra 2 OCR. The text, and the code that made it, are in the
<a href="{REPO}">tropical-agriculturist</a> repository. Running heads are removed and a paragraph broken by a page
turn is joined. The text has not been corrected by hand. When in doubt, read the scan beside it, which follows the
text as you scroll; the small markers in the text show where each printed page begins.</p>
<h2>How the articles were split</h2>
<p>The journal has no reliable printed list of its articles before 1928, so each issue was split at its headings: a
language model labelled every heading-like line as a department heading, an article title, a subhead, a byline or
none of these. Checked against the printed contents tables of 174 issues (1928–45), 84% of the listed titles begin an
article here (about 10% of printed titles were never captured by the OCR; such an article runs on from the one before
it). Against the printed subject indexes of 1881–1927, 88% of the entries printed as headings begin an article. So an
“article” here is sometimes two short notes together, or half of a long one. Titles printed in capitals are shown in
title case; the heading as printed is given under each article. The section named for an article is the last
department heading before it and is the least reliable field.</p>
<h2>Figures and tables</h2>
<p class="warn">The OCR's figures are not checked. Tables are shown as the OCR read them, and columns can be
shifted or merged: read prices, quantities and analyses from the scan.</p>
<h2>Commodities and places</h2>
<p>Each article lists the commodities and places it names. Commodities are matched against the
<a href="https://github.com/jburnford/spark-drive-archive">Global Ghost Acres</a> commodity vocabulary, the same one
the <a href="https://jimclifford.ca/the_economist/">Economist edition</a> uses, so a commodity has the same
identifier in both. Places are matched against three reviewed tables of printed names linked to Wikidata: the
Economist edition's growths, ports and markets; the Ceylon and imperial places of the Imperial Careers project; and
the planting districts, provinces and towns this journal names most often. A place is shown by the name the journal
prints, with the Wikidata label after it where that differs: “Ceylon (British Ceylon)”, “Calcutta (Kolkata
district)”. A tag says a name is printed in the article; it is a finding aid, not a finding. Words are matched as
printed, so “Victoria” the colony can be a Victoria of another kind, and a name the tables do not hold is not
tagged at all: an estate, a village, “America”.</p>
<h2>What is not here</h2>
<p>Volumes 24, 25, 29, 36, 46 and 47 are not among the scans. Produce sales lists, brokers' reports, advertisements
and the printed indexes are not treated as articles. The Supplement, which carried the <i>Agricultural Magazine</i>
and the <i>Literary Register</i>, is listed after the main journal in its issue. Some volumes were bound as
half-years whose monthly issues could not be separated; they appear as one span, such as January–June 1906.
Illustrations are not reproduced: see the scan.</p>
<h2>Citing</h2>
<p>Each article has a fixed address and a citation to the printed page. Cite the printed volume and page; the
address helps others find the text. Printed page numbers are read from the page by the OCR and are sometimes
missing or wrong; the scan page number always matches the Internet Archive's.</p>
<p class="small">Built {today} by <code>site/build_site.py</code> in the <a href="{REPO}">tropical-agriculturist</a>
repository. Page images are served by the Internet Archive. Search by <a href="https://pagefind.app/">Pagefind</a>.
Design after <a href="https://jimclifford.ca/">jimclifford.ca</a> and its
<a href="https://jimclifford.ca/the_economist/">reading edition of The Economist</a>; set in Atkinson Hyperlegible Next
(Braille Institute, <a href="{base}/assets/fonts/OFL.txt">SIL Open Font License</a>). Press <b>d</b> for dark mode.</p></main>"""
    (out / "about.html").write_text(page(base, "About", body), encoding="utf-8")
    body = f"""<main class="page"><h1>Page not found</h1>
<p>Try the <a href="{base}/">list of issues</a> or <a href="{base}/search.html">search</a>.</p></main>"""
    (out / "404.html").write_text(page(base, "Page not found", body), encoding="utf-8")
    (out / "README.md").write_text(f"""# {SITE}

A static site for reading *{NAME}* (Colombo, 1881–1945), split into articles, with each article's text beside
the Internet Archive scan of its page.

**Site:** {ORIGIN}{base}/

{n_iss:,} issues, {n_art:,} articles. The text is machine OCR (Chandra 2) and has not been checked by hand.

This repository holds only the built site. The text, the article split and the builder (`site/build_site.py`) are
in [tropical-agriculturist]({REPO}). The search index (Pagefind) is published beside it as `{search.strip('/')}`.
Page images are served by the Internet Archive.
""", encoding="utf-8")

    # ---- commodities and places
    by_id = {r["id"]: r for r in flat}
    T = {}                                   # (kind, tag id) -> {label, forms, arts: [(record, n)]}
    tagf = ROOT / "site/tags/article_tags.tsv.gz"
    art_tags = collections.defaultdict(lambda: collections.defaultdict(list))
    if tagf.exists():
        with gzip.open(tagf, "rt", encoding="utf-8") as f:
            for t in csv.DictReader(f, delimiter="\t"):
                r = by_id.get(t["id"])
                if r is None:
                    continue
                e = T.setdefault((t["tag_type"], t["tag_id"]), {"label": t["label"], "forms": collections.Counter(), "arts": []})
                e["arts"].append((r, int(t["n"])))
                for fm in t["forms"].split("; "):
                    e["forms"][fm] += 1
    ADJ = re.compile(r"(ian|ean|ish|ese|can|ench|utch|man|ic|iss)s?$")
    for (kind, tid), e in T.items():
        e["slug"] = tid.replace(":", "-")
        e["name"] = e["label"]
        if kind == "place":                  # the name the journal prints, then Wikidata's where it differs
            printed = next((fm for fm, _ in e["forms"].most_common() if not ADJ.search(fm)), None)
            if printed and printed.lower() != e["label"].lower():
                e["name"] = f'{printed} ({e["label"]})'
        for r, n in e["arts"]:
            art_tags[r["id"]][kind].append((e["slug"], e["name"], n))
    for d in art_tags.values():
        for k in d:
            d[k].sort(key=lambda x: -x[2])

    def art_li(r, n):
        u = r["_u"]
        return (f'<li><span><a href="{base}/a/{u["ikey"]}/{u["file"]}">{esc(u["title"])}</a></span>'
                f'<span class="pg">{u["date"]}{" · " + str(n) + "×" if n > 1 else ""}</span></li>')

    for kind, plural, noun in (("commodity", "commodities", "Commodities"), ("place", "places", "Places")):
        es = sorted((e for (k, _), e in T.items() if k == kind), key=lambda e: (-len(e["arts"]), e["name"]))
        (out / kind).mkdir(exist_ok=True)
        lis = []
        for e in es:
            forms = ", ".join(fm for fm, _ in e["forms"].most_common(4))
            lis.append(f'<li><a href="{base}/{kind}/{e["slug"]}.html">{esc(e["name"])}</a> '
                       f'<span class="small">{len(e["arts"]):,} articles · {esc(forms)}</span></li>')
            tid = e["slug"].replace("htc-", "htc:")
            crumb = (f'<a href="{base}/{plural}.html">{noun}</a> · ' +
                     (f'concept {tid} in the Global Ghost Acres vocabulary' if kind == "commodity" else
                      f'<a href="https://www.wikidata.org/wiki/{tid}">Wikidata {tid}</a>'))
            note = (f'<p class="small">{len(e["arts"]):,} articles print a name for this {kind}: '
                    f'{esc(", ".join(f"{fm} ({c:,})" for fm, c in e["forms"].most_common(8)))}. '
                    f'A name is a finding aid, not a finding: read the article.</p>')
            years = collections.defaultdict(list)
            for r, n in e["arts"]:
                years[r["issue"][:4]].append((r, n))
            if len(e["arts"]) <= 300:
                body = "".join(f'<h2 class="sec">{y}</h2><ul class="plain toc">' + "".join(art_li(r, n) for r, n in years[y]) + "</ul>"
                               for y in sorted(years))
                body = f'<div class="toc">{body}</div>'
            else:
                (out / kind / e["slug"]).mkdir(exist_ok=True)
                body = '<ul class="plain">' + "".join(
                    f'<li><a href="{base}/{kind}/{e["slug"]}/{y}.html">{y}</a> <span class="small">{len(years[y]):,} articles</span></li>'
                    for y in sorted(years)) + "</ul>"
                ys = sorted(years)
                for i, y in enumerate(ys):
                    pv = f'← <a href="{ys[i-1]}.html">{ys[i-1]}</a>' if i else ""
                    nx = f'<a href="{ys[i+1]}.html">{ys[i+1]}</a> →' if i + 1 < len(ys) else ""
                    yb = (f'<main class="page"><p class="meta"><a href="{base}/{plural}.html">{noun}</a> · '
                          f'<a href="{base}/{kind}/{e["slug"]}.html">{esc(e["name"])}</a></p><h1>{esc(e["name"])}, {y}</h1>'
                          f'<p class="small">{len(years[y]):,} articles of {y} print a name for this {kind}; the number after a date is how often.</p>'
                          f'<div class="toc"><ul class="plain toc">{"".join(art_li(r, n) for r, n in years[y])}</ul></div>'
                          f'<div class="pager"><span>{pv}</span><span>{nx}</span></div></main>')
                    (out / kind / e["slug"] / f"{y}.html").write_text(page(base, f'{e["name"]}, {y}', yb), encoding="utf-8")
            (out / kind / f'{e["slug"]}.html').write_text(page(base, e["name"],
                f'<main class="page"><p class="meta">{crumb}</p><h1>{esc(e["name"])}</h1>{note}{body}</main>'), encoding="utf-8")
        body = (f'<main class="page"><h1>{noun}</h1>\n<p class="small">{len(es):,} {plural} named in the articles, most often named first, '
                f'with the forms they are printed in.</p>\n<div class="search-box"><input type="search" id="filter" '
                f'placeholder="Filter {plural}…" aria-label="Filter {plural}"></div>\n<ul class="plain filtered">{"".join(lis)}</ul></main>')
        (out / f"{plural}.html").write_text(page(base, noun, body, [f"{base}/assets/filter.js"]), encoding="utf-8")
    print(f"{len(T)} commodity and place pages", flush=True)

    # ---- article pages
    G.update(base=base, out=out, by_doc=by_doc, folio=folio, maxpage=maxpage, tags=art_tags)
    docs = sorted(by_doc, key=lambda d: -len(by_doc[d]))
    done = nomark = 0
    with multiprocessing.get_context("fork").Pool(a.jobs) as pool:
        for doc, n, nm in pool.imap_unordered(build_doc, docs):
            done += n
            nomark += nm
            print(f"\r{done}/{n_art} articles", end="", file=sys.stderr, flush=True)
    print(f"\nwrote {done} article pages to {out} ({nomark} without page markers: text could not be re-aligned to pages)")


if __name__ == "__main__":
    main()
