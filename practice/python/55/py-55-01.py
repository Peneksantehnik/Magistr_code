parts = input().split()
ok = len(parts) == 2 and parts[0] in ('forward', 'left', 'right') and parts[1].isdecimal() and (len(parts[1]) <= 3) and (1 <= int(parts[1]) <= 180)
print('можно' if ok else 'отклонено')
