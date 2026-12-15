import argparse
from rich.console import Console
from rich.live import Live
from rich.table import Table
p=argparse.ArgumentParser();p.add_argument('--read',type=int,default=12)
a=p.parse_args()
def make(i):
    t=Table();t.add_column('Книга');t.add_column('Страницы')
    t.add_row('Остров',f'{max(0,min(i,20))}/20');t.add_row('Город','8/8')
    return t
with Live(make(0),console=Console(width=60),auto_refresh=False) as box:
    box.update(make(a.read),refresh=True)
