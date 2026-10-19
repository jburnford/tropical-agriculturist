import json, re, sys, collections
terms = {
 'climate': r'\bclimat(?:e|es|ic)\b',
 'rainfall': r'\brainfall\b',
 'drought': r'\bdroughts?\b',
 'denudation': r'\bdenud(?:ation|ed|ing)\b',
 'deforest': r'\b(?:de-?forest\w*|disforest\w*)\b',
 'forest reserve': r'\bforest reserves?\b',
 'erosion': r'\berosion\b',
 'soil wash': r'\b(?:soil[- ]wash|wash(?:ing)? (?:of|away) (?:the )?soil|wash of soil)\b',
 'exhaust soil': r'\bexhaust(?:ed|ion)(?: of)?(?: the)? soils?\b|\bsoil exhaustion\b',
 'leaf disease': r'\bleaf[- ]disease\b|\bhemileia\b',
 'shade trees': r'\bshade[- ]trees?\b',
 'green manur': r'\bgreen[- ]manur\w*\b',
 'silt': r'\bsilt(?:ing|ed)?\b',
}
rx = {k: re.compile(v, re.I) for k,v in terms.items()}
words = collections.Counter(); hits = collections.defaultdict(collections.Counter); arts = collections.defaultdict(collections.Counter)
byl = collections.Counter(); n = collections.Counter()
mod = {'forest': collections.Counter(), 'soil': collections.Counter(), 'climate': collections.Counter()}
mrx = {k: re.compile(r'\b([a-z]+) '+k+r's?\b', re.I) for k in mod}
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article': continue
    y = int(a['issue'][:4]); p = y//5*5
    t = a['text']; words[p] += a['words']; n[p]+=1
    if a.get('byline'): byl[p]+=1
    for k,r in rx.items():
        c = len(r.findall(t))
        if c: hits[k][p]+=c; arts[k][p]+=1
    for k,r in mrx.items():
        for m in r.findall(t): mod[k][m.lower()]+=1
ps = sorted(words)
print('period  ' + ' '.join(f'{p:>6}' for p in ps))
print('Mwords  ' + ' '.join(f'{words[p]/1e6:6.2f}' for p in ps))
print('byline% ' + ' '.join(f'{100*byl[p]/n[p]:6.1f}' for p in ps))
for k in terms:
    print(f'{k[:14]:14} ' + ' '.join(f'{hits[k][p]/words[p]*1e6:6.0f}' for p in ps), ' total', sum(hits[k].values()), 'arts', sum(arts[k].values()))
stop=set('the of and a in to on for with by from is as that this or at an be are was which its their our all any no'.split())
for k,c in mod.items():
    print(k, [(w,x) for w,x in c.most_common(60) if w not in stop][:30])
