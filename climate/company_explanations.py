import json, re, sys, collections, random
random.seed(11)
title = re.compile(r'\b(?:COMPANY|CO\.)[, ]*(?:LIMITED|LTD)|\bLIMITED\b|\bESTATES? CO|\bTEA CO\b|DIRECTORS.? REPORT|GENERAL MEETING|SHAREHOLDERS', re.I)
crop = re.compile(r'\b(?:crop|yield|output|outturn|out-turn)\b', re.I)
short = re.compile(r'\b(?:short(?:fall|age)?|deficien\w*|below (?:the )?estimate|less than (?:the )?estimate|fell short|falling off|decrease[d]?)\b', re.I)
cause = re.compile(r'\b(?:due to|owing to|caused by|attributed to|attributable to|the result of|in consequence of|on account of|by reason of)\b([^.;]{0,140})', re.I)
cats = {
 'weather': r'weather|drought|dry|rain|wet|monsoon|season|flood|hail|wind|frost|climat',
 'disease/pest': r'blight|disease|helopeltis|mosquito|leaf|pest|insect|fungus|canker|grub|beetle|hemileia',
 'labour': r'labour|cool(?:y|ie)|kangan|immigra|cholera|sickness',
 'management': r'plucking|prun\w*|fine[r]? |quality|manur|cultivat|supply|abandon|sold|purchase',
 'market/exchange': r'exchange|rupee|price|market|freight|depreciat',
}
crx = {k: re.compile(v, re.I) for k,v in cats.items()}
N=0; withshort=0; explained=0; catc=collections.Counter(); bycat_year=collections.Counter(); samples=collections.defaultdict(list); years=collections.Counter()
for line in open(sys.argv[1]):
    a=json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article' or not title.search(a['title']): continue
    y=int(a['issue'][:4]); N+=1; years[y//5*5]+=1; t=a['text']
    found=set(); hit=False
    for s in re.split(r'(?<=[.;])\s+', t):
        if crop.search(s) and short.search(s):
            hit=True
            m=cause.search(s)
            if m:
                for k,r in crx.items():
                    if r.search(m.group(1)): found.add(k); 
                    if r.search(m.group(1)) and len(samples[k])<200: samples[k].append((a['issue'], a['title'][:40], s[:260].replace('\n',' ')))
    if hit: withshort+=1
    if found: explained+=1
    for k in found: catc[k]+=1
print('company-report articles', N, dict(sorted(years.items())))
print('with a crop-shortfall sentence', withshort, '| shortfall sentence giving a cause', explained)
print('reports citing each cause (a report can cite several):', catc.most_common())
for k in cats:
    print(f'\n## {k}')
    for x in random.sample(samples[k], min(3,len(samples[k]))): print('---', x[0], '|', x[1], '|', x[2])
