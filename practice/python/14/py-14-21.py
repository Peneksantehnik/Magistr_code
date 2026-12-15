def hit(x, y):
    d = x * x + y * y
    if d <= 1:
        return 3
    if d <= 16:
        return 1
    return 0
score = 0
for i in range(int(input())):
    score += hit(int(input()), int(input()))
print(score)
