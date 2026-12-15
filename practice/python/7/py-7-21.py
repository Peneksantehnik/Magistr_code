m = int(input())
if m <= 20:
    print(30)
elif m <= 100:
    print(30 + (m - 11) // 10 * 5)
else:
    print('посылка')
