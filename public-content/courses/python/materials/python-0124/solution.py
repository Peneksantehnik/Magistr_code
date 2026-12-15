def verify(moves):
    rods=[[2,1],[],[]]
    for a,b in moves:
        if a==b or not 0<=a<3 or not 0<=b<3 or not rods[a]:return False
        disk=rods[a][-1]
        if rods[b] and rods[b][-1]<disk:return False
        rods[b].append(rods[a].pop())
    return rods[2]==[2,1]
assert not verify([(0,1),(0,1)]) and not verify([(0,1)])
assert verify([(0,1),(0,2),(1,2)])
print('Маршрут принят: 3 хода')
