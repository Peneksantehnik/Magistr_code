import sys

def run(program):
    pc = reg = 0
    for step in range(50):
        op, arg = program[pc]
        print(pc, op, reg)
        pc += 1
        if op == 'LOAD':
            reg = arg
        elif op == 'ADD':
            reg += arg
        elif op == 'JNZ' and reg:
            pc = arg
        elif op == 'HALT':
            return reg
    raise ValueError('Превышен предел шагов')

initial = int(sys.argv[1]) if len(sys.argv)>1 else 3
if not 1 <= initial <= 15:
    raise SystemExit('Стартовое A от 1 до 15')
assert run([('LOAD',initial),('ADD',-1),('JNZ',1),('HALT',0)])==0
print('HALT: A=0')
