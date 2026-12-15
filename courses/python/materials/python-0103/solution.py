import sys
CLUES={'журнал':'Ключ брали Алиса и Лев.','витрина':'След синей краски.','алиса':'Работала только с бумагой.','лев':'Красил макет синей краской.','ира':'Была в другом зале.'}
def investigate(ask):
    found=set()
    while True:
        cmd=ask('журнал / витрина / алиса / лев / ира / блокнот / итог / выход: ').strip().lower()
        if cmd=='выход':return False
        if cmd in CLUES:
            found.add(cmd); print(CLUES[cmd])
        elif cmd=='блокнот':
            for item in sorted(found):print(item,CLUES[item])
        elif cmd=='итог':
            if not {'журнал','витрина','лев'}<=found:
                print('Не хватает доказательств')
            elif ask('Имя: ').strip().lower()=='лев':
                print('Дело раскрыто. У Льва были ключ и синяя краска.');return True
            else:print('Версия не объясняет обе улики')
        else:print('Команда не найдена')
if '--smoke' in sys.argv:
    actions=iter(['итог','журнал','витрина','лев','итог','ира','итог','лев'])
    assert investigate(lambda _:next(actions))
else:
    try:
        while investigate(input) and input('Снова (д/н)? ').lower()=='д':pass
    except EOFError:pass
