s=input('Четыре цифры: ').strip()
if len(s)!=4 or any(c not in '0123456789' for c in s) or len(set(s))==1:
    raise SystemExit('Нужны четыре цифры, не все одинаковые')
for _ in range(8):
    print(s)
    if s=='6174':break
    a=''.join(sorted(s))
    s=f'{int(a[::-1])-int(a):04}'
else:raise RuntimeError('Предел шагов')
