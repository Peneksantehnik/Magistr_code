n = int(input())
if n > 5000:
    print('лимит')
elif n % 100:
    print('номинал')
else:
    print(n // 100)
