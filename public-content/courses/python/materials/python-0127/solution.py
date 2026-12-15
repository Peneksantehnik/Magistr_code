import argparse
from difflib import HtmlDiff
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('files',nargs='*');args=p.parse_args()
a,b=['08:00 кружок','10:00 бассейн'],['08:30 кружок','10:00 бассейн','12:00 обед']
if args.files:
    if len(args.files)!=2:p.error('Два имени файла')
    a,b=[Path(n).read_text(encoding='utf-8').splitlines() for n in args.files]
s=HtmlDiff().make_file(a,b,'Было','Стало',charset='utf-8')
Path('diff.html').write_text(s,encoding='utf-8')
assert 'diff_add' in s and 'diff_chg' in s
print('diff.html')
