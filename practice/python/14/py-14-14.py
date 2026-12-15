def stairs(char, h):
    for i in range(1, h + 1):
        print(char * i)
stairs(input(), int(input()))
