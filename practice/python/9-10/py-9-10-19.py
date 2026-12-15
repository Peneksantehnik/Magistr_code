w = int(input())
bag = int(input())
choice = input()
reward = 10
if choice == 'снять':
    reward = 4
else:
    w = w + bag
if w > 80:
    reward = 0
print(w, reward)
