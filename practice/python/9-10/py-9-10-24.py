n = int(input())
k = int(input())
if int(input()):
    k = -k
gate = (n - 1 + k) % 6 + 1
if gate == 1:
    print(gate, 'дом')
else:
    print(gate, 'путь')
