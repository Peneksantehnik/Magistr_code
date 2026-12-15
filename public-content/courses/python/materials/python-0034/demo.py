def valid(text):
    if len(text) != 6:
        return False
    for ch in text:
        if ch not in '0123456789':
            return False
    total = 0
    for i in range(5):
        total += int(text[i]) * (1 if i%2 == 0 else 3)
    return (total + int(text[5])) % 10 == 0
assert valid('012342')
assert not valid('012344') and not valid('12a342')
for text in ['012342','012344','12a342']:
    print(text, 'да' if valid(text) else 'нет')
