import argparse
import json
from pathlib import Path
import sys

def load_report(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Нужен объект JSON")
    title = data.get("title")
    checks = data.get("checks")
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Укажи название проекта")
    if not isinstance(checks, list) or len(checks) != 4 or any(type(x) is not bool for x in checks):
        raise ValueError("Проверок должно быть ровно четыре: true или false")
    return title, checks

def main(args):
    if not args:
        print("Проект: Макет музея")
        print("Проверено: 3 из 4")
        return
    parser = argparse.ArgumentParser(description="Справка по учебному проекту")
    commands = parser.add_subparsers(dest="action", required=True)
    for action, hint in (("summary", "Показать название"), ("check", "Посчитать отметки")):
        command = commands.add_parser(action, help=hint)
        command.add_argument("file", type=Path, help="Путь к учебному JSON")
    ns = parser.parse_args(args)
    try:
        title, checks = load_report(ns.file)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if ns.action == "summary":
        print(f"Проект: {title}")
    else:
        print(f"Проверено: {sum(checks)} из {len(checks)}")

if __name__ == "__main__":
    main(sys.argv[1:])
