def limit(n):
    return max(0, min(10, n))
count = 0
for n in range(-20, 21):
    x = limit(n)
    assert 0 <= x <= 10
    if 0 <= n <= 10:
        assert x == n
    assert limit(x) == x
    count += 1
print(count)
