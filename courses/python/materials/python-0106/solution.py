from calendar import monthrange,monthcalendar
import sys
def render(year,month,notes):
    last=monthrange(year,month)[1]
    assert all(1<=d<=last for d in notes)
    print(f'{year}-{month:02d}: {last} дней')
    print('Пн Вт Ср Чт Пт Сб Вс')
    for week in monthcalendar(year,month):
        print(' '.join(f'{day:2}'+('*' if day in notes else ' ') if day else '   ' for day in week))
    for key in sorted(notes):print(f'{key}: {notes[key]}')
def app():
    while True:
        r=input('Год и месяц или q: ').strip()
        if r=='q':return
        try:
            y,m=map(int,r.split())
            if not 1<=y<=9999 or not 1<=m<=12:raise ValueError
            last=monthrange(y,m)[1]
        except ValueError:
            print('Неверный год или месяц');continue
        notes={}
        while True:
            s=input('День и заметка; Enter — готово: ').strip()
            if not s:break
            try:
                day,msg=s.split(maxsplit=1);day=int(day)
                if not 1<=day<=last:raise ValueError
                notes[day]=msg
            except ValueError:print('Проверьте день и текст')
        render(y,m,notes)
if '--smoke' in sys.argv:
    assert monthrange(2023,2)[1]==28 and monthrange(2024,2)[1]==29
    render(2024,2,{29:'контрольная'})
else:
    try:app()
    except EOFError:pass
