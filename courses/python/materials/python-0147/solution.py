import json,tempfile
from pathlib import Path
rows=[{'id':1,'name':'архив'},{'id':2,'name':'черновик'},{'id':3,'name':'карта'}]
rows=[r for r in rows if r['id']!=2]
with tempfile.TemporaryDirectory() as d:
    db=Path(d)/'table.json';db.write_text(json.dumps(rows),encoding='utf-8')
    again=json.loads(db.read_text(encoding='utf-8'))
index={r['name']:r['id'] for r in again}
linear=next(r['id'] for r in again if r['name']=='карта')
assert linear==index['карта']==3 and 'черновик' not in index
print('карта:',linear,'проверок списка:',len(again),'обращений к индексу: 1')
