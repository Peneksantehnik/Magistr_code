from pathlib import Path
from csv import DictReader
from xml.etree import ElementTree as ET
with Path('people.csv').open(encoding='utf-8',newline='') as source:
    for i,row in enumerate(DictReader(source),1):
        doc=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='640',height='300',viewBox='0 0 640 300')
        ET.SubElement(doc,'rect',width='640',height='300',fill='#eaf3ff')
        ET.SubElement(doc,'text',x='38',y='90',fill='#1a406b',style='font: 30px sans-serif').text='Карточка участия'
        ET.SubElement(doc,'text',x='38',y='155',fill='#102d51',style='font: 24px sans-serif').text=row['name'][:40]
        name=f'card-{i}.svg';ET.ElementTree(doc).write(name,encoding='utf-8')
        assert len(ET.parse(name).getroot())==3
        print(name)
