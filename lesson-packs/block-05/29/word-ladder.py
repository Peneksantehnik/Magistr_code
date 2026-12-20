# Словесный маршрут — игра с превращениями
def one_letter(a,b):
    if len(a)!=len(b):
        return False
    differences=0
    for i in range(len(a)):
        if a[i]!=b[i]:
            differences+=1
    return differences==1

def next_words(words,current,visited):
    result=[]
    for word in words:
        if word not in visited and one_letter(current,word):
            result.append(word)
    return result

def show_chain(visited):
    result=''
    for word in visited:
        if result!='':
            result+=' -> '
        result+=word
    print(result)

words=['COLD','CORD','CARD','WARD','WARM','GOLD','GOLF','BOLD','WORD','WORM','WORK','FORK','FORM','FARM','BOLT']
visited=['COLD']
current='COLD'
finished=False
print('Словесный маршрут. Цель: WARM')
while True:
    print('Текущее:',current,'| ходов осталось:',7-len(visited))
    print('1 Ход | 2 Подсказка | 3 Цепочка | 4 Перезапуск | 0 Выход')
    cmd=input('Команда: ')
    if cmd=='0':
        print('Работа завершена')
        break
    elif cmd=='4':
        visited=['COLD']
        current='COLD'
        finished=False
        print('Перезапуск')
    elif cmd=='3':
        show_chain(visited)
    elif cmd=='2':
        if finished:
            print('Раунд завершён')
        else:
            print('Варианты:')
            for word in next_words(words,current,visited):
                print(word)
    elif cmd=='1':
        if finished:
            print('Раунд завершён')
            continue
        word=input('Следующее слово: ').strip().upper()
        if word not in next_words(words,current,visited):
            print('Недопустимый ход')
            continue
        current=word
        visited.append(word)
        if current=='WARM':
            print('Победа за',len(visited)-1,'ходов')
            finished=True
        elif len(visited)==7:
            print('Лимит ходов исчерпан')
            finished=True
        elif len(next_words(words,current,visited))==0:
            print('Тупик: допустимых ходов нет')
            finished=True
    else:
        print('Неизвестная команда')
