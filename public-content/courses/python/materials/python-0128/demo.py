from dis import get_instructions
def before(x):return x+2*4
def after(x):return (x+2)*4
for func in (before,after):
    for item in get_instructions(func):print(item.opname,item.argrepr)
    print('Результат:',func(3))
assert before(3)==11 and after(3)==20
