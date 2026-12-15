from io import StringIO
doc = StringIO()
for i in range(int(input())):
    print(input(), file=doc)
doc.seek(0)
print(sum((1 for line in doc if line.strip())))
