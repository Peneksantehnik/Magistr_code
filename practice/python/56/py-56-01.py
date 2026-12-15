run = score = 0
for c in input():
    run = run + 1 if c == '+' else 0
    score += run
print(score)
