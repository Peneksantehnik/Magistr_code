from html.parser import HTMLParser

class Tree(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack=[]
    def handle_starttag(self,tag,attrs):
        print('  '*len(self.stack)+tag)
        self.stack.append(tag)
    def handle_endtag(self,tag):
        if not self.stack or self.stack.pop()!=tag:
            raise ValueError('Нарушена вложенность')

p=Tree()
p.feed('<main><p><em>Текст</em></p></main>')
assert not p.stack
try:
    Tree().feed('<p></div>')
except ValueError:
    print('Неверное закрытие обнаружено')
else:
    raise AssertionError
