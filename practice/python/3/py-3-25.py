now = int(input()) * 60 + int(input())
train = int(input()) * 60 + int(input())
print((train - now) % 1440)
