now = 497
first = 480
last = 540
interval = 15
if now > last:
    print('рейсов нет')
elif now <= first:
    print(first - now)
else:
    print((first - now) % interval)
