"""Диспетчер выставки: выбирает ближайшую стойку для робота."""


def choose_stand(left: int, right: int) -> str:
    """Если расстояния равны, выбирает левую стойку."""
    if left <= right:
        return "Л"
    return "П"


def main() -> None:
    print("Диспетчер выставки")
    print("Вводи два целых неотрицательных расстояния через пробел.")
    print("Например: 4 9. Пустая строка завершает программу.")
    while True:
        try:
            line = input("Левая и правая стойки, м: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not line:
            break
        parts = line.split()
        if len(parts) != 2:
            print("Нужно ровно два числа.")
            continue
        try:
            left, right = map(int, parts)
        except ValueError:
            print("Нужны целые числа.")
            continue
        if left < 0 or right < 0:
            print("Расстояние не может быть отрицательным.")
            continue
        stand = choose_stand(left, right)
        if stand == "Л":
            print(f"Левая стойка, {left} м.")
        else:
            print(f"Правая стойка, {right} м.")
    print("Диспетчер завершил смену.")


if __name__ == "__main__":
    main()
