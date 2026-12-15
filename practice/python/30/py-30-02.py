from io import StringIO
doc = StringIO()
for i in range(int(input())):
    print(input(), file=doc)
doc.seek(0)
hits = [str(i) for i, line in enumerate(doc, 1) if line.startswith('ERROR ')]
print(' '.join(hits) or 'чисто')
