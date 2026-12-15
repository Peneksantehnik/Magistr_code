import sys
def divide(total,people):
    return total//people,total%people
def output(n,k):
    base,extra=divide(n,k)
    print(f'{base} коп.; доплачивают: {extra} чел.')
if '--interactive' not in sys.argv:output(1000,3)
else:
    try:
        while True:
            raw=input('Сумма в копейках и число участников или q: ').strip()
            if raw.lower()=='q':break
            try:
                n,k=map(int,raw.split())
                if n<0 or k<1:raise ValueError
                output(n,k)
            except ValueError:print('Проверьте данные')
    except EOFError:pass
