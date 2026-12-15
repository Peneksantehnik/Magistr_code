s = input()
if s.count('rel="next"'):
    print('дальше')
elif s.count('rel="prev"'):
    print('конец')
else:
    print('одна')
