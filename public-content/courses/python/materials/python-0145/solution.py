from collections import Counter
from pathlib import Path
import re
for row in Path('texts.txt').read_text(encoding='utf-8').splitlines():
    words=re.findall(r'[^\W\d_]+',row)
    base=Counter(words);common=Counter(w.casefold() for w in words)
    print('До:',dict(base))
    print('После:',dict(common))
