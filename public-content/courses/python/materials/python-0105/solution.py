import sys
MAP={'домик':('ручей','луг'),'ручей':('домик','холм'),'луг':('домик','холм'),'холм':('ручей','луг')}
plants={'ручей':'мята','луг':'клевер','холм':'чабрец'}
def play(ask,hours=8):
    where='домик'; basket=set()
    while hours>=0:
        print(where,hours,', '.join(sorted(basket)))
        if where=='домик' and len(basket)==3:
            print('Гербарий собран.');return True
        if not hours:break
        cmd=ask(', '.join(MAP[where])+', собрать, выход: ').strip().lower()
        if cmd=='выход':return False
        if cmd in MAP[where]:
            where=cmd;hours-=1
        elif cmd=='собрать' and where in plants and plants[where] not in basket:
            basket.add(plants[where]);hours-=1
        else:print('Недоступно')
    print('Стемнело.');return False
if '--smoke' in sys.argv:
    route=iter(['ручей','собрать','холм','собрать','луг','собрать','домик'])
    assert play(lambda _: next(route))
    assert not play(lambda _:'ручей',1)
else:
    try:
        while True:
            play(input)
            if input('Снова (д/н)? ').lower()!='д':break
    except EOFError:pass
