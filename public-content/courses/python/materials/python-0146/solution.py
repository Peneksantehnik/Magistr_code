import csv
from collections import Counter
with open('sample.csv',encoding='utf-8') as f:
    entries=list(csv.DictReader(f))
for key in ['created','acquired']:
    counts=Counter(r['classification'] for r in entries if r[key].startswith('199'))
    print(key,counts.most_common(1))
