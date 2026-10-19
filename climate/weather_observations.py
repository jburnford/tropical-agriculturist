import json, re, sys, random, collections
random.seed(3)
rain = re.compile(r'\b\d{1,3}(?:\.\d{1,2})?\s*(?:inches|in\.|")\s*(?:of\s+)?(?:rain|rainfall)\b|\brainfall\b[^.]{0,60}?\b\d{1,3}\.\d{1,2}\b', re.I)
rice = re.compile(r'\brice\b', re.I); short = re.compile(r'\b(?:ration\w*|scarcit\w*|shortage|famine|control|Burma)\b', re.I)
expl = re.compile(r'\b(?:due to|owing to|caused by|attributed to|the result of|in consequence of)\b[^.]{0,80}?\b(?:weather|season|drought|rain\w*|monsoon|Providence|nature|climate)\b', re.I)
ttl = re.compile(r'planting report|district report|weather|crop report|planters.? association', re.I)
W=collections.Counter(); R=collections.Counter(); RA=collections.Counter(); E=collections.Counter(); T=collections.Counter(); samp=[]; rs=[]; ex=[]
for line in open(sys.argv[1]):
    a=json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article': continue
    y=int(a['issue'][:4]); p=y//10*10; t=a['text']; W[p]+=a['words']
    n=len(rain.findall(t))
    if n: R[p]+=n; RA[p]+=1; samp.append((a['issue'],a['title'][:50],a.get('byline','')[:30]))
    e=expl.findall(t); E[p]+=len(e)
    if e and random.random()<0.01: 
        m=expl.search(t); ex.append((a['issue'], t[max(0,m.start()-120):m.end()+40].replace('\n',' ')))
    if ttl.search(a['title']): T[p]+=1
    if 1940<=y<=1946:
        for m in rice.finditer(t):
            w=t[max(0,m.start()-150):m.end()+150]
            if short.search(w): rs.append((a['issue'], w.replace('\n',' ')))
ps=sorted(W)
print('rain-figure hits/Mword', {p:round(R[p]/W[p]*1e6) for p in ps}, 'articles', dict(RA))
print('"due to <weather>" explanations/Mword', {p:round(E[p]/W[p]*1e6) for p in ps})
print('recurring report titles', dict(T))
print('rain-figure article samples', random.sample(samp,8))
print('rice+shortage windows 1940-46:', len(rs))
for x in random.sample(rs, min(4,len(rs))): print('---',x[0],x[1][:300])
for x in random.sample(ex, min(6,len(ex))): print('===',x[0],x[1])
