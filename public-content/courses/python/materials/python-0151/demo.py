def mean(values):
    return sum(values)/len(values) if values else None
data=[1,2]
assert mean([]) is None and mean([0,0])==0 and mean(data)==1.5 and data==[1,2]
print('4 проверки контракта')
