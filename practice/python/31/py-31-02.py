n = int(input())
a = int(input())
b = int(input())
hits = [str(i) for i in range(a, n + 1, a) if i in range(b, n + 1, b)]
print(' '.join(hits) or 'нет')
