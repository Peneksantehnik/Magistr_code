import json
from pathlib import Path
from viztracer import VizTracer
def transform(n):return n*n
def calculate(n):return sum(transform(x) for x in range(n))
with VizTracer(output_file='trace.json',verbose=0):
    print('Суммы:',calculate(3),calculate(5))
rows=json.loads(Path('trace.json').read_text())['traceEvents']
count=sum('transform (' in row.get('name','') for row in rows)
assert count==8
print('Вызовы:',count)
