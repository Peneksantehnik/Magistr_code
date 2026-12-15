from csv import DictReader
finish=0; delays=[]
with open('arrivals.csv',encoding='utf-8') as f:
    rows=sorted(((int(r['arrive']),int(r['duration'])) for r in DictReader(f)),key=lambda x:x[0])
for arrive,duration in rows:
    if min(arrive,duration)<0:raise ValueError('Время неотрицательное')
    start=max(finish,arrive)
    finish=start+duration
    delays.append(start-arrive)
    print(arrive,start,finish)
if delays:print('Среднее:',sum(delays)/len(delays),'максимум:',max(delays))
