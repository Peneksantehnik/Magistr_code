counts = {}
for w in input().lower().split():
    counts[w] = counts.get(w, 0) + 1
word = max(counts, key=counts.get)
print(word, counts[word])
