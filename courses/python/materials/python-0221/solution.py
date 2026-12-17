"""A small supervised text classifier trained on fictional editing notes."""
from collections import Counter
import math
import re
import sys

TRAINING = {
    "структура": ["вступление абзац вывод", "аргумент вывод абзац", "порядок абзацев вступление"],
    "язык": ["слово повтор выражение", "орфография слово ошибка", "повтор фразы выражение"],
}

def tokens(text):
    return re.findall(r"[а-яё]+", text.casefold())

def train(training):
    return {category: Counter(word for line in lines for word in tokens(line))
            for category, lines in training.items()}

def classify(text, model):
    vocabulary = set().union(*(counts for counts in model.values()))
    evidence = [word for word in tokens(text) if word in vocabulary]
    if not evidence:
        return "нужна проверка"
    scores = {}
    for category, counts in model.items():
        total = sum(counts.values()) + len(vocabulary)
        # Uniform class prior for this balanced dataset; add-one smoothing.
        scores[category] = sum(math.log((counts[word] + 1) / total) for word in evidence)
    first, second = sorted(scores, key=scores.get, reverse=True)
    return "нужна проверка" if math.isclose(scores[first], scores[second]) else first

def main(args):
    model = train(TRAINING)
    notes = ["абзац вывод", "слово повтор", "маяк"] if not args else [" ".join(args)]
    for note in notes:
        print(f"{note} → {classify(note, model)}")

if __name__ == "__main__":
    main(sys.argv[1:])
