"""Впиши условие в choose_stand, затем запусти этот файл."""


def choose_stand(left: int, right: int) -> str:
    # Верни "Л" для левой стойки или "П" для правой.
    # При равенстве расстояний выбирай левую.
    return "?"


CASES = (
    (4, 9, "Л"),
    (8, 3, "П"),
    (6, 6, "Л"),
    (0, 5, "Л"),
    (7, 0, "П"),
)

if __name__ == "__main__":
    passed = 0
    for left, right, expected in CASES:
        actual = choose_stand(left, right)
        if expected == actual:
            print(f"✓ {left} и {right}: {actual}")
            passed += 1
        else:
            print(f"× {left} и {right}: ожидалось {expected}, получилось {actual}")
    print(f"Пройдено: {passed} из {len(CASES)}")
