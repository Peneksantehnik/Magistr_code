s = input()
all_links = s.count('href="')
remote = s.count('href="https://')
if all_links:
    print((all_links - remote) * 100 // all_links)
else:
    print(0)
