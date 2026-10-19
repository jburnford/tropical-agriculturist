import json, re, sys, collections
T = {
 # energy
 'firewood/fuel': r'\bfire-?wood\b|\bfuel\b',
 'coal': r'\bcoal\b',
 'oil engine/liquid fuel': r'\boil[- ]engines?\b|\bliquid fuel\b|\bcrude oil\b',
 'hydro-electric': r'\bhydro-?electric\w*\b|\bwater[- ]power\b',
 # nitrogen/fertiliser
 'sulphate of ammonia': r'\bsulphate of ammonia\b',
 'nitrate of soda': r'\bnitrate of soda\b|\bchili saltpetre\b|\bchilean nitrate\b',
 'guano': r'\bguano\b',
 'basic slag': r'\bbasic slag\b',
 'artificial manure': r'\bartificial manures?\b|\bchemical manures?\b|\bfertili[sz]ers?\b',
 # climate as data / disaster
 'rainfall return': r'\brainfall (?:returns?|records?|tables?|registers?)\b|\brain-?gauges?\b',
 'monsoon fail': r'\b(?:failure of|failed|weak|late) (?:the )?(?:south-west |north-east |s\.-?w\. |n\.-?e\. )?monsoons?\b',
 'famine': r'\bfamines?\b',
 'flood': r'\bfloods?\b',
 'locust': r'\blocusts?\b',
 # biota
 'lantana': r'\blantana\b',
 'acclimatis': r'\bacclimati[sz]\w*\b',
 'Kew': r'\bKew\b',
 'pest/blight': r'\bblights?\b|\bpests?\b',
 # labour/land
 'coolie': r'\bcool(?:y|ie|ies)\b',
 'immigration': r'\bimmigra\w*\b',
 'kangany': r'\bkangan(?:y|i|ies)\b',
 'malaria': r'\bmalaria\w*\b',
 'chena': r'\bchenas?\b',
 'waste land/crown land': r'\bwaste lands?\b|\bcrown lands?\b',
 'village(r)s': r'\bvillagers?\b',
 # capital
 'dividend': r'\bdividends?\b',
 'Mincing Lane': r'\bMincing Lane\b',
 'over-production': r'\bover-?production\b',
 'restriction scheme': r'\brestriction\b',
 'machinery': r'\bmachinery\b',
}
rx = {k: re.compile(v, re.I if k not in ('Kew','Mincing Lane') else 0) for k,v in T.items()}
src = re.compile(r'\((?:From|Abridged from|Extracted from)\s+(?:the\s+)?\*?([A-Z][^,)\*]{3,50})')
W = collections.Counter(); H = collections.defaultdict(collections.Counter); S = collections.defaultdict(collections.Counter)
for line in open(sys.argv[1]):
    a = json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article': continue
    p = int(a['issue'][:4])//10*10; t = a['text']; W[p] += a['words']
    for k,r in rx.items():
        c = len(r.findall(t))
        if c: H[k][p] += c
    for m in src.findall(t): S[p][m.strip().rstrip('.')] += 1
ps = sorted(W)
print(f'{"per Mword":24}' + ''.join(f'{p:>7}' for p in ps))
for k in T: print(f'{k:24}' + ''.join(f'{H[k][p]/W[p]*1e6:7.0f}' for p in ps) + f'   n={sum(H[k].values())}')
for p in ps: print(p, sum(S[p].values()), S[p].most_common(12))
