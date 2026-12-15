from datetime import date,timedelta
def dates(first,last):
    result=[]
    while first<=last:
        result.append(first)
        first+=timedelta(days=1)
    return result
a,b=date(2026,1,31),date(2026,2,1)
assert dates(a,a)==[a] and dates(a,b)==[a,b] and dates(b,a)==[]
print('Границы проверены')
