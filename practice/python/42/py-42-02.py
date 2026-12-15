page = 1
for i in range(int(input())):
    name, count = input().rsplit(' ', 1)
    end = page + int(count) - 1
    print(name, str(page) + '-' + str(end))
    page = end + 1
