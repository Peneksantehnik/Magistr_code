n = int(input())
if n // 100 == n % 10 * 10 + n // 10 % 10:
    print('да')
else:
    print('нет')
