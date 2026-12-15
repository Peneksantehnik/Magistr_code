def average(values):
    if len(values) == 0:
        return None
    return sum(values)/len(values)
assert average([3,9]) == 6
assert average([0]) == 0
assert average([]) is None
print(average([3,9]), average([0]), average([]))
