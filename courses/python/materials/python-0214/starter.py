"""Живое дерево — родной Python 3, без Turtle и сторонних пакетов."""
import argparse
import math
from collections import Counter
from pathlib import Path

PALETTE = ("#E7B166", "#E1BE78", "#C6CC83", "#9ED18D", "#73D4A3",
           "#62CDC1", "#66C3D7", "#81BBEA")


def branches(depth, ratio=0.66, turn=29):
    """Каждая запись: (уровень, x1, y1, x2, y2, длина)."""
    if not 1 <= depth <= 8 or not 0.45 <= ratio <= 0.75 or not 15 <= turn <= 49:
        raise ValueError("Глубина 1–8, масштаб 0.45–0.75, угол 15–49°.")
    lines = []

    def grow(level, x, y, angle, length):
        theta = math.radians(angle)
        nx = x + length * math.sin(theta)
        ny = y - length * math.cos(theta)
        lines.append((level, x, y, nx, ny, length))
        if level == depth:
            return
        # Добавь два вызова grow() с уровнем level + 1.
        # Оба начинают с (nx, ny); углы расходятся на turn.
        # Уменьши длину через ratio. Базовый случай уже готов.

    grow(1, 180, 228, 0, 62)
    return lines


def render(lines):
    elements = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="270" viewBox="0 0 360 270">',
        '<title>Живое дерево — учебный SVG</title>',
        '<rect width="360" height="270" rx="14" fill="#16293B"/>',
        '<line x1="24" y1="228" x2="336" y2="228" stroke="#688095" stroke-dasharray="4 5"/>',
    ]
    for level, x1, y1, x2, y2, _ in lines:
        stroke = max(1.0, 5.2 * (0.72 ** (level - 1)))
        elements.append(
            f'<line class="branch" data-level="{level}" x1="{x1:.5f}" y1="{y1:.5f}" '
            f'x2="{x2:.5f}" y2="{y2:.5f}" stroke="{PALETTE[level - 1]}" '
            f'stroke-width="{stroke:.3f}" stroke-linecap="round"/>'
        )
    elements.append("</svg>")
    return "\n".join(elements) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Сравни две генерации и открой SVG.")
    parser.add_argument("--depth", type=int, default=4, help="1–8")
    parser.add_argument("--ratio", type=float, default=0.66, help="0.45–0.75")
    parser.add_argument("--angle", type=int, default=29, help="15–49°")
    parser.add_argument("--output", type=Path, default=Path("tree.svg"))
    args = parser.parse_args()
    if args.output.suffix.lower() != ".svg":
        parser.error("Имя файла должно заканчиваться на .svg.")
    try:
        lines = branches(args.depth, args.ratio, args.angle)
        # Не перезаписываем уже сохранённые рисунки.
        with args.output.open("x", encoding="utf-8") as file:
            file.write(render(lines))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    counts = Counter(level for level,*_ in lines)
    print(f"Всего ветвей: {len(lines)}. По уровням: " +
          ", ".join(str(counts[level]) for level in sorted(counts)))
    print("Открой в браузере:", args.output)


if __name__ == "__main__":
    main()
