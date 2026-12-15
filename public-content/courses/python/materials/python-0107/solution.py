import csv,sys
from pathlib import Path
def cards(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        rdr=csv.DictReader(f)
        if not {'question','answer'}<=set(rdr.fieldnames or []):raise ValueError('Нужны question и answer')
        return [(x['question'].strip(),x['answer'].strip()) for x in rdr if x['question'] and x['answer']]
def round_(items,ask):
    wrong=[]
    for q,a in items:
        if ask(q+' ').strip().casefold()==a.casefold():print('Верно')
        else:
            print('Ответ:',a);wrong.append((q,a))
    return wrong
def practice(items,ask):
    if not items:print('Нет карточек');return 0
    wrong=round_(items,ask);print('На повтор:',len(wrong))
    left=round_(wrong,ask);print('Осталось ошибок:',len(left))
    return len(left)
try:
    items=cards(Path(__file__).with_name('cards.csv'))
    if '--smoke' in sys.argv:
        values=iter(['13','вода','12'])
        assert practice(items,lambda _:next(values))==0
    else:practice(items,input)
except (OSError,ValueError) as e: print('Не удалось загрузить:',e)
except EOFError:pass
