files = set(input().split())
print(' '.join((f for f in ['main.py', 'README.md', 'tests.py'] if f not in files)) or 'готово')
