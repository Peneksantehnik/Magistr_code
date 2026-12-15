from pathlib import Path
def luminance(rgb):
    def channel(x):
        x/=255
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    r,g,b=[channel(x) for x in bytes.fromhex(rgb)]
    return .2126*r+.7152*g+.0722*b
pairs=[('000000','ffffff'),('355687','ecf3ff'),('a14300','fff3dc'),('767676','eeeeee'),('ffffff','885db9')]
def contrast(pair):
    a, b = sorted(luminance(color) for color in pair)
    return (b + .05) / (a + .05)

els = []
for i, pair in enumerate(sorted(pairs, key=contrast, reverse=True)):
    fg, bg = pair
    ratio = contrast(pair)
    y = 12 + i * 52
    els.append(f'<rect x="12" y="{y}" width="275" height="44" rx="9" fill="#{bg}"/><text x="25" y="{y+28}" fill="#{fg}" font-size="19">Контраст {ratio:.2f}:1</text>')
    print(f'{ratio:.2f}:1')
Path('contrast.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="280">'+''.join(els)+'</svg>',encoding='utf-8')
