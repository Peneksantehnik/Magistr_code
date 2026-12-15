s = input()
print(len(s) - 3 * s.count('<b>') - 4 * s.count('</b>'))
