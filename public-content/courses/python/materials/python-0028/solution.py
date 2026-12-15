import json
from math import cos, sin, tau
from pathlib import Path
from xml.etree import ElementTree as ET

def point(i):
    a = tau * i / 36
    return 100 + 90*cos(a), 100 + 90*sin(a)

config = json.loads(Path('config.json').read_text(encoding='utf-8'))
for k in config['multipliers']:
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 200 200',
                     width='200', height='200', stroke='#26467d')
    for i in range(36):
        x, y = point(i)
        a, b = point(i*k % 36)
        ET.SubElement(svg, 'line', x1=f'{x:.2f}', y1=f'{y:.2f}', x2=f'{a:.2f}', y2=f'{b:.2f}')
    path = Path(f'pattern-{k}.svg')
    ET.ElementTree(svg).write(path, encoding='utf-8')
    assert len(ET.parse(path).getroot()) == 36
    print(f'pattern-{k}.svg: 36 отрезков')
