import sys
def divisors(n):
    if not 1<=n<=10**9:raise ValueError
    small=[];large=[];d=1
    while d*d<=n:
        if n%d==0:
            small.append(d)
            if d*d!=n:large.append(n//d)
        d+=1
    return small+large[::-1]
if '--smoke' in sys.argv:
    assert divisors(1)==[1] and divisors(97)==[1,97]
    print(divisors(36))
else:
    try:
        while True:
            x=input('Число от 1 до 10^9, q — выход: ').strip()
            if x=='q':break
            try:
                ds=divisors(int(x));print(ds,'простое' if len(ds)==2 else 'не простое')
            except ValueError:print('Неверный ввод')
    except EOFError:pass
