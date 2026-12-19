total = int(input())
done = int(input())
capacity = int(input())
remaining = total - done
batches = (remaining + capacity - 1) // capacity
print("Осталось:", remaining)
print("Партий:", batches)
