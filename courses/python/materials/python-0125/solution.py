n,a,b=map(int,input().split())
if not (0<=n<=100000 and 0<=a<=200 and 0<=b<=200):raise SystemExit('Выход за пределы')
best=(n,0,0,0)
for x in range(a+1):
    for y in range(b+1):
        left=n-12*x-6*y
        if left>=0:best=min(best,(left,x+y,x,y))
print(best[2],best[3],best[0])
