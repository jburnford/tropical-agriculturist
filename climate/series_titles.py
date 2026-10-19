import json, re, sys, collections
C=collections.Counter(); ex=collections.defaultdict(list)
pats = {
 'company': re.compile(r'\b(?:COMPANY|CO\.)[, ]*(?:LIMITED|LTD)|\bLIMITED\b|\bESTATES? CO|\bTEA CO\b|DIRECTORS.? REPORT|GENERAL MEETING|SHAREHOLDERS', re.I),
 'district/planting': re.compile(r'PLANTING (?:REPORT|NOTES)|DISTRICT (?:REPORT|NOTES)|UP-?COUNTRY|PLANTING AND WEATHER|WEATHER AND (?:PLANTING|CROPS)|NOTES FROM|CROP REPORT|REPORT FROM', re.I),
 'rainfall': re.compile(r'RAINFALL|METEOROLOG|WEATHER', re.I),
}
for line in open(sys.argv[1]):
    a=json.loads(line)
    if not a.get('canonical') or a.get('kind','article')!='article': continue
    t=a['title']
    for k,r in pats.items():
        if r.search(t):
            C[(k,int(a['issue'][:4])//5*5)]+=1
            if len(ex[k])<4000: ex[k].append(re.sub(r'[\W\d]+',' ',t).strip().upper()[:40])
for k in pats:
    print(k, {p:C[(k,p)] for p in range(1880,1950,5)})
    print('  top title shapes:', collections.Counter(ex[k]).most_common(25))
