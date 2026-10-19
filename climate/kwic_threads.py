import json, re, sys, random, collections
random.seed(7)
Q = {
 'famine~labour 1876-1905': (re.compile(r'\bfamines?\b', re.I), re.compile(r'\b(?:cool(?:y|ie|ies)|labour|immigra\w*|kangan\w*)\b', re.I), 1876, 1905),
 'chena~forest/denud 1881-1945': (re.compile(r'\bchenas?\b', re.I), re.compile(r'\b(?:forests?|denud\w*|destr\w*|clear\w*|burn\w*)\b', re.I), 1881, 1945),
 'sulphate ammonia~gas/coal/synthetic': (re.compile(r'\bsulphate of ammonia\b', re.I), re.compile(r'\b(?:gas[- ]?works|coal|coke|synthetic|by-?product|Germany|German)\b', re.I), 1881, 1945),
 'firewood~forest/factory': (re.compile(r'\bfire-?wood\b', re.I), re.compile(r'\b(?:forests?|factor(?:y|ies)|jungle|supply|scarc\w*|eucalypt\w*|grevillea)\b', re.I), 1881, 1945),
 'malaria~drought 1930s': (re.compile(r'\bmalaria\w*\b', re.I), re.compile(r'\b(?:drought|epidemic|monsoon|rainfall)\b', re.I), 1930, 1940),
}
hits = collections.defaultdict(list); cnt = collections.Counter()
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article': continue
    y = int(a['issue'][:4]); t = a['text']
    for k,(r1,r2,y0,y1) in Q.items():
        if not (y0 <= y <= y1): continue
        for m in r1.finditer(t):
            win = t[max(0,m.start()-160):m.end()+160]
            if r2.search(win):
                cnt[k]+=1; hits[k].append((a['issue'], a['title'][:45], win.replace('\n',' ')))
for k in Q:
    print(f'\n##### {k}: {cnt[k]} windows')
    for h in random.sample(hits[k], min(5, len(hits[k]))): print('---', h[0], '|', h[1], '|', h[2])
