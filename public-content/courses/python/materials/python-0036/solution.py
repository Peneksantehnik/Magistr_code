from graphlib import CycleError, TopologicalSorter
def order(graph):
    try:
        return ' → '.join(TopologicalSorter(graph).static_order())
    except CycleError:
        return 'Цикл'
assert order({'a':['b'],'b':['a']}) == 'Цикл'
print(order({'монтаж':['озвучка'],'озвучка':['текст'],'текст':[]}))
print(order({'a':['b'],'b':['a']}))
