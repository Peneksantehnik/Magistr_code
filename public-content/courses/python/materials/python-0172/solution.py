def highest(values):
    if not values:
        raise ValueError("Нужен хотя бы один показатель")

    def from_index(index):
        if index == len(values) - 1:
            return values[index]
        tail = from_index(index + 1)
        return values[index] if values[index] > tail else tail

    return from_index(0)

cases = [([-9], -9), ([-10, -5, -12], -5), ([8, 3, 1], 8),
         ([1, 3, 8], 8), ([7, 7, 2], 7)]
for values, expected in cases:
    assert highest(values) == expected
try:
    highest([])
except ValueError:
    print("6 из 6. Датчики проверены, пустой список отклонён.")
else:
    raise AssertionError("Пустой список нужно отклонить")
