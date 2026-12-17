from cmd import Cmd
import sys

class Workshop(Cmd):
    intro = "Командный помощник мастерской. Напиши help."
    prompt = "мастерская> "

    def do_hint(self, topic):
        """hint ТЕМА — подсказка. Темы: бумага, картон."""
        tips = {
            "бумага": "Бумага: расправь сгиб.",
            "картон": "Картон: отметь линии сгиба.",
        }
        print(tips.get(topic.strip().casefold(), "Не знаю тему. Напиши help hint."))
        return False

    def default(self, line):
        print("Не знаю команду. Напиши help.")

    def do_exit(self, _):
        """Закончить сеанс."""
        print("Сеанс завершён.")
        return True

    do_EOF = do_exit

if __name__ == "__main__":
    bot = Workshop()
    if sys.argv[1:] == ["--interactive"]:
        bot.cmdloop()
    else:
        for line in ("hint бумага", "hint дерево", "пример", "exit"):
            if bot.onecmd(line):
                break
