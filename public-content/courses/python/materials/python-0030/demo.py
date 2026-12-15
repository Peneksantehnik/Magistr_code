for index in range(2):
    r = 2.8 if index == 0 else 4.0
    x, y = 0.2, 0.200001
    for step in range(50):
        x = r*x*(1-x)
        y = r*y*(1-y)
    print(f'r={r}: {abs(x-y):.8f}')
