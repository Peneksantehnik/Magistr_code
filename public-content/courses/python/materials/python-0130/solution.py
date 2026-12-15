import argparse
from pyfiglet import Figlet
p=argparse.ArgumentParser();p.add_argument('title',nargs='?',default='Lab')
p.add_argument('--font',choices=['standard','slant'],default='slant')
a=p.parse_args()
if not a.title.strip() or not a.title.isascii() or not a.title.isprintable() or len(a.title)>20:p.error('Короткая печатная латиница')
rows=Figlet(font=a.font,width=72).renderText(a.title).rstrip().splitlines()
assert rows
print('\n'.join(rows));print('Размер:',max(map(len,rows)),len(rows))
