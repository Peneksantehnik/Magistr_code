done = set()
error = ''
for i in range(int(input())):
    name, *required = input().split()
    if not set(required) <= done and (not error):
        error = name
    done.add(name)
print(error or 'порядок верный')
