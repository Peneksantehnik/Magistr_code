"""Model immutable edits to a museum label; all data is fictional."""
from dataclasses import dataclass, fields, replace

@dataclass(frozen=True)
class Label:
    title: str
    room: int
    on_display: bool = True

    def __post_init__(self):
        if not self.title.strip() or self.room < 1:
            raise ValueError("Нужны непустое название и положительный номер зала")

def changes(old, new):
    return [f"{field.name}: {getattr(old, field.name)} → {getattr(new, field.name)}"
            for field in fields(Label)
            if getattr(old, field.name) != getattr(new, field.name)]

def main():
    before = Label("Макет маяка", 2)
    after = replace(before, room=5, on_display=False)
    for line in changes(before, after):
        print(line)
    print(f"Исходный зал: {before.room}")
    print("Копия без правок совпадает:", before == replace(before))

if __name__ == "__main__":
    main()
