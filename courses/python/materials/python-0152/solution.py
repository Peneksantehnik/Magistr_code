import sys
def update(state,command):
    running,n=state
    if command=='start':running=True
    elif command=='stop':running=False
    elif command=='tick' and running:n+=1
    elif command=='reset':running,n=False,0
    return running,n
def trial(seq):
    v=(False,0)
    for item in seq:
        v=update(v,item);print(item,v[1])
    return v
if '--smoke' in sys.argv:
    assert trial('start tick tick stop tick'.split())==(False,2)
    assert trial(['reset'])==(False,0)
else:trial((t.strip() for t in sys.stdin))
