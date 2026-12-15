import sys
def chance(number,sides,target):
    if not 1<=number<=8 or not 2<=sides<=20:raise ValueError
    hist={0:1}
    for _ in range(number):
        updated={}
        for total,count in hist.items():
            for i in range(1,sides+1):
                updated[total+i]=updated.get(total+i,0)+count
        hist=updated
    return sum(count for total,count in hist.items() if total>=target),sides**number
def compare(n,a,b,goal):
    for s in (a,b):
        won,total=chance(n,s,goal);print(f'{n}d{s}: {won}/{total} ({won/total:.2%})')
if '--smoke' in sys.argv:
    assert chance(2,6,7)==(21,36) and chance(1,6,7)==(0,6)
    compare(2,6,4,7)
else:
    try:
        while True:
            x=input('Число кубиков, грани A, грани B, порог; либо q: ').strip()
            if x=='q':break
            try:compare(*map(int,x.split()))
            except (ValueError,TypeError):print('Неверные параметры')
    except EOFError:pass
