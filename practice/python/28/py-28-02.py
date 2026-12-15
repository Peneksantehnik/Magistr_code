a = list(map(int, input().split()))
result = [str(x) for x in a if x * len(a) > sum(a)]
print(' '.join(result) or 'нет')
