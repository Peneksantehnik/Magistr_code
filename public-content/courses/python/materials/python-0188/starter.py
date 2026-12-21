"""Учебный симулятор игрового события. Запуск: python starter.py."""


class Attempt:
    def __init__(self, threshold):
        self.threshold = threshold
        self.finished = False

    def touch(self, speed):
        """Первое касание даёт результат; повтор события игнорируется."""
        # 1. Если попытка уже завершена, верни None.
        # 2. Отметь первое касание.
        # 3. Сравни скорость с порогом и верни одну из подписей.
        return "Дополни функцию"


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
