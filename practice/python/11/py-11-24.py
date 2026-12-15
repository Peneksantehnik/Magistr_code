h = input()
r = h.count('lang="ru"')
e = h.count('lang="en"')
if r and e:
    print('оба')
elif r:
    print('ru')
elif e:
    print('en')
else:
    print('нет')
