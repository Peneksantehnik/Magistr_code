def down(n):
    print(n)
    if n > 0:
        down(n - 1)
down(int(input()))
