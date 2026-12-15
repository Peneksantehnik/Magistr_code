import sys
def waiting(now):
    first,last,interval=480,540,15
    if now>last:return 'рейсов нет'
    if now<=first:return first-now
    return (first-now)%interval
if '--interactive' not in sys.argv:print(waiting(497))
else:
    try:
        while True:
            raw=input('Минуты от полуночи или q: ').strip()
            if raw.lower()=='q':break
            try:
                n=int(raw)
                if not 0<=n<1440:raise ValueError
                print(waiting(n))
            except ValueError:print('Введите число от 0 до 1439')
    except EOFError:pass
