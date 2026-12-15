def read_score():
    x = int(input())
    while not 1 <= x <= 5:
        x = int(input())
    return x
print(read_score() + read_score() + read_score())
