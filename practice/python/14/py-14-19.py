def fee(m):
    if m == 0:
        return 0
    return min(300, 80 + (m - 1) // 60 * 50)
print(fee(int(input())) + fee(int(input())))
