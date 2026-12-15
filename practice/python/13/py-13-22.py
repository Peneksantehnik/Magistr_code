n = int(input())
bits = ''
if n == 0:
    bits = '0'
while n:
    bits = str(n % 2) + bits
    n //= 2
print(bits)
