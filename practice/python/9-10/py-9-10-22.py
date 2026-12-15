a = int(input())
if a == 42:
    print(10)
else:
    hint = int(input())
    b = int(input())
    if b != 42:
        print(0)
    elif hint:
        print(3)
    else:
        print(6)
