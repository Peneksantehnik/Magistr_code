from random import Random
import sys

def race(rng,length,favorite,capture=lambda p: None):
    names=['Луна','Клён','Мох']
    positions=[0,0,0]
    for turn in range(1,201):
        positions=[min(length,old+rng.randint(0,2)) for old in positions]
        capture(positions)
        for i,name in enumerate(names):
            print('*' if i==favorite else ' ',name,'-'*positions[i]+'@')
        done=[names[i] for i in range(3) if positions[i]==length]
        if done:
            print('Финиш за',turn,'ходов.')
            print('Победители:',', '.join(done))
            return turn

def smoke():
    from PIL import Image,ImageDraw
    frames=[]
    def capture(pos):
        image=Image.new('RGB',(420,150),'#101d30');d=ImageDraw.Draw(image)
        for i,x in enumerate(pos):
            y=35+i*42
            d.line((24,y,364,y), fill='#526783', width=3)
            d.ellipse((24+x*34-7,y-7,24+x*34+7,y+7),fill=['#87d5a6','#80bafb','#f5ce82'][i])
        frames.append(image)
    assert race(Random(11),10,1,capture)==7
    frames[0].save('race.gif',save_all=True,append_images=frames[1:],duration=220,loop=0)

if '--smoke' in sys.argv:smoke()
else:
    try:
        while True:
            chosen=input('Улитка 1–3, q для выхода: ').strip()
            if chosen=='q':break
            if chosen not in ('1','2','3'):continue
            length=input('Длина 6–24: ').strip()
            if length.isascii() and length.isdecimal() and 6<=int(length)<=24:
                race(Random(),int(length),int(chosen)-1)
            else:print('Некорректная длина')
    except EOFError:pass
