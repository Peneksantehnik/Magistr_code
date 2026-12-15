m = int(input())
d = int(input())
limit = 31
if m == 2:
    limit = 28
elif m == 4 or m == 6 or m == 9 or (m == 11):
    limit = 30
if 1 <= m <= 12 and 1 <= d <= limit:
    print('да')
else:
    print('нет')
