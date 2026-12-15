goal = int(input())
total = 0
answer = 0
for i in range(1, int(input()) + 1):
    total += int(input())
    if total >= goal:
        answer = i
        break
print(answer)
