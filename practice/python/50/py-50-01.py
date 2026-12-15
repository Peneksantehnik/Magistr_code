class Player:

    def __init__(self, name):
        self.name = name
players = [Player(s) for s in input().split()]
print(*(p.name for p in reversed(players)))
