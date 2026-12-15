s = input()
if s.count('<h1>') == 1 and s.count('</h1>') == 1 and (not s.count('<h1></h1>')):
    print('годно')
else:
    print('правка')
