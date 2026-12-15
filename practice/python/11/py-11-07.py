s = input()
if s.count('<h3>'):
    print(3)
elif s.count('<h2>'):
    print(2)
elif s.count('<h1>'):
    print(1)
else:
    print(0)
