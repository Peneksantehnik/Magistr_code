while True:
    try:
        a, b = map(int, input().split())
        print(a / b)
        break
    except ValueError:
        print('формат')
    except ZeroDivisionError:
        print('ноль')
