"""Учебный симулятор игрового события. Запуск: python solution.py."""


class Attempt:
    def __init__(self, threshold):
        self.threshold = threshold
        self.finished = False

    def touch(self, speed):
        """Первое касание даёт результат; повтор события игнорируется."""
        if self.finished:
            return None
        self.finished = True
        if speed <= self.threshold:
            return "Мягкая посадка"
        return "Слишком быстро"


def run_tests():
    slow = Attempt(3)
    fast = Attempt(3)
    edge = Attempt(6)
    tests = (
        (slow.touch(2), "Мягкая посадка"),
        (slow.touch(2), None),
        (fast.touch(6), "Слишком быстро"),
        (fast.touch(2), None),
        (edge.touch(6), "Мягкая посадка"),
    )
    passed = 0
    for value, expected in tests:
        print("Получено:", value, "Ожидается:", expected)
        passed += value == expected
    print(f"{passed} из {len(tests)}. Порог посадки.")


if __name__ == "__main__":
    run_tests()
