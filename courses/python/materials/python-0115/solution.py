from xml.etree import ElementTree as ET
from pathlib import Path
root=ET.parse('feed.xml')
names=[]
for item in root.findall('./channel/item'):
    name=(item.findtext('title') or '').strip()
    if name and name not in names:names.append(name)
Path('digest.md').write_text('# Дайджест\n'+''.join('- '+s+'\n' for s in names),encoding='utf-8')
print(len(names),'заголовка')
