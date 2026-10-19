"""Size the three recurring series and count official rain returns by year.
Usage: python3 series_sizes.py ../articles/articles.jsonl"""
import json, re, sys, collections
title = re.compile(r'\b(?:COMPANY|CO\.)[, ]*(?:LIMITED|LTD)|\bLIMITED\b|\bESTATES? CO|\bTEA CO\b|DIRECTORS.? REPORT|GENERAL MEETING|SHAREHOLDERS', re.I)
dist = re.compile(r'PLANTING (?:REPORT|NOTES)|UP-?COUNTRY PLANTING|PLANTING REPORTS?', re.I)
rain = re.compile(r'METEOROLOGICAL OBSERVATIONS (?:FOR|TAKEN|DURING)|MONTHLY RETURN OF RAIN|RAINFALL (?:RETURN|FOR THE MONTH)', re.I)
size = {k: [0, 0] for k in ('company', 'district', 'rain_return')}
ry = collections.Counter()
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get('canonical') or a.get('kind', 'article') != 'article':
        continue
    for k, hit in (('company', title.search(a['title'])), ('district', dist.search(a['title'])),
                   ('rain_return', rain.search(a['text']))):
        if hit:
            size[k][0] += 1; size[k][1] += a['words']
    if rain.search(a['text']):
        ry[int(a['issue'][:4])] += 1
print('articles, words:', size)
print('rain returns by year:', dict(sorted(ry.items())))
