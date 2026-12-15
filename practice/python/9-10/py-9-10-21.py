s = 4
d = 4
if input() == 'бег':
    d = d + 3
else:
    s = s + 3
if input() == 'кольцо':
    if s < d:
        s = s * 2
    else:
        d = d * 2
print(s, d)
