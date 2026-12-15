s = input()
run = 1
out = ''
for i in range(1, len(s) + 1):
    if i < len(s) and s[i] == s[i - 1]:
        run += 1
    else:
        out += s[i - 1] + str(run)
        run = 1
print(out)
