def reply(cmd):
    return {'/start': 'Привет', '/help': 'Справка'}.get(cmd, 'Неизвестно')
print(reply(input()))
