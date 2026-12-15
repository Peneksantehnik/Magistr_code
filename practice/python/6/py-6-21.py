import math
w = int(input())
h = int(input())
dpi = int(input())
print(math.ceil(math.sqrt(w * w + h * h) / dpi))
