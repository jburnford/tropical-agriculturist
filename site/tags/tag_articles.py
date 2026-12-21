#!/usr/bin/env python3
"""Tag the Tropical Agriculturist articles with the commodities and places their text names, by the method of
the Economist reading edition (scripts/tag_economist_articles.py in Global Ghost Acres).

- Commodities: forms from the Global Ghost Acres commodity gazetteer (commodity_gazetteer.tsv, a copy), matched
  case-insensitively on word boundaries; ambiguous forms, forms under four letters (except tea), Latin binomials and the
  forms in the two skip lists are left out.
- Places: printed names with a Wikidata QID from three reviewed tables, in this order of precedence:
  curated_economist_places.tsv (a copy), curated_ta_places.tsv, reused_imperial_careers_places.tsv.
  Matched case-sensitively, longest name first; not after a title (Mr. Hatton, Queen Victoria), not before
  "rubber"/"hemp" (Para rubber, Manila hemp), not joined by a hyphen to another capitalised word.

A tag says a name is printed in the article. It is a finding aid, not a finding.
Writes article_tags.tsv.gz: id, tag_type, tag_id, label, n, forms.
"""
import collections, csv, gzip, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
WORD = re.compile(r"[A-Za-z][A-Za-z'’]*")


def read_tsv(p):
    with open(HERE / p, encoding="utf-8") as fh:
        return list(csv.DictReader([l for l in fh if not l.startswith("#")], delimiter="\t"))


def key(s, lower):
    w = WORD.findall(s.replace("’", "'"))
    return tuple(x.lower() for x in w) if lower else tuple(w)


def find(words, table, maxlen):
    i = 0
    while i < len(words):
        for n in range(min(maxlen, len(words) - i), 0, -1):
            k = tuple(words[i:i + n])
            if k in table:
                yield i, i + n, k
                i += n
                break
        else:
            i += 1


def hyphen_joined(text, spans, i, j):
    a, b = spans[i][0], spans[j - 1][1]
    return bool(re.search(r"[A-Z][A-Za-z'’]*-$", text[max(0, a - 30):a]) or re.match(r"-[A-Z]", text[b:b + 2]))


SHORT_OK = {"tea"}        # the journal's own staple is three letters long


def load():
    skip = {r["surface_norm"].lower() for r in read_tsv("curated_economist_article_skip_forms.tsv")}
    skip |= {r["surface_norm"].lower() for r in read_tsv("curated_ta_skip_forms.tsv")}
    com = {}
    for r in read_tsv("commodity_gazetteer.tsv"):
        f = r["surface_norm"].strip().lower()
        if ((len(f) < 4 and f not in SHORT_OK) or r["ambiguous_alone"].strip().lower() in ("true", "1", "yes") or f in skip
                or not r["concept_id"] or r["form_type"] == "latin_binomial"):
            continue
        k = key(f, True)
        if k and (len("".join(k)) >= 4 or f in SHORT_OK):
            com.setdefault(k, (r["concept_id"], r["pref_label"], f))
    places = {}
    for r in read_tsv("curated_economist_places.tsv"):
        if r["role"] in ("growth", "shipment", "market") and r["qid"]:
            k = key(r["name_as_printed"].replace("St.", "St"), False)
            if k:
                places.setdefault(k, (r["qid"], r["wd_label"], r["name_as_printed"]))
    by_label = {v[1]: v[0] for v in places.values()}     # one page per place: an earlier table's QID wins
    for t in ("curated_ta_places.tsv", "reused_imperial_careers_places.tsv"):
        for r in read_tsv(t):
            k = key(r["name_as_printed"].replace("St.", "St"), False)
            if k:
                qid = by_label.setdefault(r["wd_label"], r["qid"])
                places.setdefault(k, (qid, r["wd_label"], r["name_as_printed"]))
    return com, places


TITLES = {"Mr", "Mrs", "Messrs", "Sir", "Lord", "Lady", "Dr", "M", "Mme", "Capt", "Captain", "Col", "Colonel",
          "General", "Admiral", "Herr", "Senor", "Signor", "Baron", "Count", "Professor", "Prof", "Queen", "King",
          "Miss", "Rev", "Hon", "Major", "Bishop", "Lake", "Mount", "Port", "Fort", "S", "SS"}
NOT_AFTER = {"rubber", "hemp", "tinto", "regia", "street", "road", "estate", "co", "company", "hybrid"}
LONGER_BEFORE = {"Wales": {("New", "South")}, "American": {("South",), ("Central",), ("Latin",)},
                 "America": {("Tropical",), ("Latin",), ("Spanish",)}, "Province": set()}
LONGER_AFTER = {"Cape": {"Breton", "Verd", "Verde", "Cod", "Horn"}, "Straits": {"of"}, "Baltic": {"Exchange", "Provinces"}}
NEVER = {("Gulf",), ("Para",)}


def clean(t):
    t = re.sub(r"<math[^>]*>.*?</math>", " ", t, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    return re.sub(r"<[^>]+>", " ", t).replace("**", "").replace("’", "'")


def main():
    com, places = load()
    cm, pm = max(map(len, com)), max(map(len, places))
    print(f"{len(com)} commodity forms, {len(places)} place names", file=sys.stderr)
    out = HERE / "article_tags.tsv.gz"
    n_rows = n_art = 0
    with gzip.open(out, "wt", encoding="utf-8", newline="") as fo:
        w = csv.writer(fo, delimiter="\t", lineterminator="\n")
        w.writerow(["id", "tag_type", "tag_id", "label", "n", "forms"])
        for line in open(ROOT / "articles/articles.jsonl", encoding="utf-8"):
            r = json.loads(line)
            if not r["canonical"] or r["kind"] != "article":
                continue
            text = clean(r["title"] + " . " + r["text"])
            spans = [(m.start(), m.end()) for m in WORD.finditer(text)]
            words = [text[a:b] for a, b in spans]
            lower = [x.lower() for x in words]
            tags = collections.defaultdict(lambda: [0, collections.Counter(), None])
            for i, j, k in find(lower, com, cm):
                cid, label, form = com[k]
                t = tags[("commodity", cid)]
                t[0] += 1; t[1][form] += 1; t[2] = label
            for i, j, k in find(words, places, pm):
                if k in NEVER or (j < len(lower) and lower[j] in NOT_AFTER):
                    continue
                if i > 0 and words[i - 1] in TITLES:
                    continue
                if any(tuple(words[max(0, i - len(b)):i]) == b for b in LONGER_BEFORE.get(k[-1], ())):
                    continue
                if j < len(words) and words[j] in LONGER_AFTER.get(k[0], ()):
                    continue
                if hyphen_joined(text, spans, i, j):
                    continue
                qid, label, form = places[k]
                t = tags[("place", qid)]
                t[0] += 1; t[1][form] += 1; t[2] = label
            n_art += 1
            for (kind, tid), (n, forms, label) in sorted(tags.items(), key=lambda x: -x[1][0]):
                w.writerow([r["id"], kind, tid, label, n, "; ".join(f for f, _ in forms.most_common(5))])
                n_rows += 1
    print(f"wrote {n_rows} tags for {n_art} articles to {out}")


if __name__ == "__main__":
    main()
