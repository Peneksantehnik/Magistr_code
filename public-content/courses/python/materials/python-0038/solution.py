import json
from pathlib import Path
texts = json.loads(Path('documents.json').read_text(encoding='utf-8'))
index = {}
for name, body in texts.items():
    for word in body.lower().split():
        if word not in index:
            index[word] = set()
        index[word].add(name)
def find(first, second):
    return sorted(index.get(first, set()) & index.get(second, set()))
assert find('луна','телескоп') == ['астрономия']
assert find('скульптура','телескоп') == []
print(*find('луна','телескоп'))
