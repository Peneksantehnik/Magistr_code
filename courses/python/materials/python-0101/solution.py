from random import Random
import sys

def winner(hidden, exchange):
    return 3-hidden if exchange else hidden

def play():
    rng=Random()
    scores=[0,0]
    while input('Enter — раунд; q — выход: ').strip()!='q':
        hidden=rng.randint(1,2)
        print('Секрет для первого: коробка', hidden)
        input('Enter перед передачей клавиатуры: ')
        print('\n'*45)
        while True:
            answer=input('Оставить (о), поменять (п) или выйти (q)? ').strip().lower()
            if answer in ('о','п','q'):break
        if answer=='q':break
        won=winner(hidden,answer=='п')
        scores[won-1]+=1
        print('Раунд:',won,'Счёт:',*scores)

if '--smoke' in sys.argv:
    assert winner(1,True)==2 and winner(2,False)==2
    print('Обмен: выигрывает игрок 2')
else:
    try:play()
    except EOFError:pass
