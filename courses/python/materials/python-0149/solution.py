import sys
DAYS={'пн':'Python 16:00','вт':'Робототехника 17:00'}
def answer(message):
    cmd,_,arg=message.strip().partition(' ')
    if cmd=='/help':return '/day пн | /day вт | /quit'
    if cmd=='/day':return DAYS.get(arg.strip().casefold(),'Доступны пн и вт')
    return 'Неизвестная команда: /help'
if '--smoke' in sys.argv:
    assert answer('/day пн')=='Python 16:00'
    assert 'пн и вт' in answer('/day ср')
    print(answer('/day вт'))
else:
    for line in sys.stdin:
        if line.strip()=='/quit':break
        print(answer(line))
