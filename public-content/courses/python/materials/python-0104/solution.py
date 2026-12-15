import sys
actions={'еда':'сытость','сон':'энергия','игра':'настроение'}
def play(ask):
    meters={x:5 for x in actions.values()}
    day=1
    while day<=7:
        print('День',day,meters)
        name=ask('еда / сон / игра / выход: ').strip().lower()
        if name=='выход':return False
        if name not in actions:
            print('Неизвестное действие');continue
        for key in meters:
            meters[key]=min(10,max(0,meters[key]+(3 if key==actions[name] else -1)))
        if min(meters.values())==0:
            print('Питомец устал.');return False
        day+=1
    print('Семь дней пройдены.');return True
if '--smoke' in sys.argv:
    seq=iter(['?','еда','сон','игра','еда','сон','игра','еда'])
    assert play(lambda _:next(seq))
    assert not play(lambda _:'еда')
else:
    try:
        while True:
            play(input)
            if input('Новая игра (д/н)? ').lower()!='д':break
    except EOFError:pass
