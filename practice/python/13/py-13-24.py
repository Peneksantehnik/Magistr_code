prev = int(input())
cross = 0
while prev != -1:
    x = int(input())
    if x != -1 and (prev < 50 and x >= 50 or (prev >= 50 and x < 50)):
        cross += 1
    prev = x
print(cross)
