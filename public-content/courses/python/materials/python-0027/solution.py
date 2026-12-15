mask = ['.X.', 'XXX', '.X.']
filled = 0
for row in mask:
    rendered = ''
    for cell in row:
        if cell == 'X':
            rendered += '#'
            filled += 1
        else:
            rendered += ' '
    print(rendered.rstrip())
print('Пикселей:', filled)
