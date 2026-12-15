def minute(h, m):
    return 60 * h + m
a = minute(int(input()), int(input()))
b = minute(int(input()), int(input()))
print((b - a) % 1440 >= 45)
