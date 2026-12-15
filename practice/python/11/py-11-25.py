page = int(input())
n = input().count('<item>')
next_page = 0
if n == 10:
    next_page = page + 1
print((page - 1) * 10 + n, next_page)
