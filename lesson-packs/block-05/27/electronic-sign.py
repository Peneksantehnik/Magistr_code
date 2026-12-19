# Макет электронного табло
def row(text, width):
    return '|' + text + ' '*(width-len(text)) + '|'

def preview(text, width):
    border = '+' + '-'*width + '+'
    print(border)
    line = ''
    word = ''
    lines = 0
    for char in text + ' ':
        if char != ' ':
            word += char
        elif word != '':
            if len(word) > width:
                if line != '':
                    print(row(line, width))
                    lines += 1
                    line = ''
                while len(word) > width:
                    print(row(word[:width], width))
                    lines += 1
                    word = word[width:]
            if line == '':
                line = word
            elif len(line) + 1 + len(word) <= width:
                line += ' ' + word
            else:
                print(row(line, width))
                lines += 1
                line = word
            word = ''
    if line != '' or lines == 0:
        print(row(line, width))
        lines += 1
    print(border)
    print('Строк:', lines)

text = ''
width = 16
print('Макет электронного табло')
while True:
    print('1 Текст | 2 Ширина | 3 Предпросмотр | 0 Выход')
    command = input('Команда: ')
    if command == '0':
        print('Работа завершена')
        break
    elif command == '1':
        text = input('Сообщение: ')
    elif command == '2':
        value = input('Ширина 5–40: ')
        valid = value != '' and len(value) <= 2
        for char in value:
            if char not in '0123456789':
                valid = False
        if valid and 5 <= int(value) <= 40:
            width = int(value)
            print('Ширина:', width)
        else:
            print('Недопустимая ширина')
    elif command == '3':
        preview(text, width)
    else:
        print('Неизвестная команда')
