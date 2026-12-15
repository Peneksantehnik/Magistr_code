def net(s):
    return s - max(1, s * 2 // 100)
print(net(int(input())) + net(int(input())))
