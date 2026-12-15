a = [w.strip('.,').lower() for w in input().split()]
repeat = [str(i + 1) for i in range(1, len(a)) if a[i] and a[i] == a[i - 1]]
print(' '.join(repeat) or 'нет')
