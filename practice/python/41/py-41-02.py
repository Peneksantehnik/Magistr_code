chats = {}
for i in range(int(input())):
    chat, cmd = input().split()
    chats[chat] = 0 if cmd == 'reset' else chats.get(chat, 0) + 1
    print(chats[chat])
