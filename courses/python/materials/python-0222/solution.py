from enum import Enum, auto

class Turn(Enum):
    PLAYER = auto()
    NPC = auto()
    END = auto()

class Game:
    allowed = {
        Turn.PLAYER: {Turn.NPC},
        Turn.NPC: {Turn.PLAYER, Turn.END},
        Turn.END: set(),
    }

    def __init__(self):
        self.turn = Turn.PLAYER

    def go(self, target):
        old = self.turn
        if target not in self.allowed[old]:
            raise ValueError(f"{old.name} → {target.name}")
        self.turn = target
        return f"{old.name} → {target.name}"

def demo():
    game = Game()
    for target in (Turn.NPC, Turn.END, Turn.PLAYER):
        try:
            print(game.go(target))
        except ValueError as error:
            print("Запрещено:", error)
    print("Итог:", game.turn.name)

if __name__ == "__main__":
    demo()
