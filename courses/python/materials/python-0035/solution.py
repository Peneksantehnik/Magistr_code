def counts(text):
    return len(text.splitlines()), len(text.split()), len(text.encode('utf-8'))
assert counts('') == (0,0,0)
assert counts('Hi\n') == (1,1,3)
print(*counts('Привет мир\n'))
