def clamp(x, a, b):
    return max(min(a, b), min(max(a, b), x))
print(clamp(int(input()), int(input()), int(input())))
