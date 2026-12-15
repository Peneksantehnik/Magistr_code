def fraction(words, word, size):
    sample=words.split()[:size]
    return sample.count(word)/len(sample)

a=('и дом и лес '+'и '*16)
b=('и стол и стул '+'мир '*16)
c=('луна река поле снег '+'и '*16)
for size in (4,20):
    base=fraction(a,'и',size)
    other=[abs(base-fraction(t,'и',size)) for t in (b,c)]
    label='B' if other[0]<other[1] else 'C'
    assert label == ('B' if size==4 else 'C')
    print(f'{size} слов: ближе A и {label}')
