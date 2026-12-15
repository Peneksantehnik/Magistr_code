s = input()
print(len(s) - 4 * s.count('&amp;') - 3 * s.count('&lt;'))
