w = int(input())
h = int(input())
frames = int(input())
size = w * h * frames * 4
print("Байты:", size)
print("КиБ:", size // 1024)
print("Остаток:", size % 1024)
