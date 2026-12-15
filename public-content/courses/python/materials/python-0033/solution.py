text = 'title \n\t\nworks\n'
for number, line in enumerate(text.splitlines(), 1):
    if line.endswith((' ', '\t')):
        print(number, 'TEXT' if line.strip() else 'BLANK')
