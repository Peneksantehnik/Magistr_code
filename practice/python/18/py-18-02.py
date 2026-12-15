working = 0
staged = 0
saved = 0
for i in range(int(input())):
    command = input()
    if command == "edit":
        working += 1
    elif command == "add":
        staged = working
    elif command == "commit":
        saved = staged
print(saved, staged, working)
