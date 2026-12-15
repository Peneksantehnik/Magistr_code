import argparse,math,struct,wave
p=argparse.ArgumentParser(); p.add_argument('pitch',type=int,nargs='?',default=440)
pitch=p.parse_args().pitch
if not 100<=pitch<=1200:p.error('Частота 100–1200 Гц')
rate=8000;n=2400;frames=bytearray()
for f in (pitch,pitch*1.25):
    for i in range(n):
        envelope=min(1,i/100,(n-1-i)/100)
        frames.extend(struct.pack('<h',round(10000*envelope*math.sin(math.tau*f*i/rate))))
with wave.open('notes.wav','wb') as w:
    w.setparams((1,2,rate,0,'NONE',''));w.writeframes(frames)
with wave.open('notes.wav','rb') as w:
    assert w.getnframes()==4800 and w.getframerate()==8000
print('4800 mono PCM')
