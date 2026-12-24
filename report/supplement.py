"""Independent node-level statistics missing from the original GPSS report."""
from collections import deque
from heapq import heappush,heappop
from random import Random
import numpy as np
def sim(mode,seed=2505):
    closed=mode=='C'
    rng=Random(seed)
    q=[deque() for i in range(3)]
    free=[3,1,1]
    events=[];stats=[[],[],[],[]]
    def start(j):
        while q[j] and free[j]:
            t,entry,wait=q[j].popleft()
            free[j]-=1
            d=rng.expovariate(1/[10,5,1.5][j])
            heappush(events,(now+d,j,entry,wait+now-t,t,now-t))
    def join(j,entry,wait):
        q[j].append((now,entry,wait))
        start(j)
    now=0.
    if closed:
        for i in range(8):join(0,0.,0.)
    else:heappush(events,(0,3,0,0,0,0))
    while events:
        now,j,entry,wait,t,w=heappop(events)
        if now>3000000:break
        if j==3:
            join(0,now,0)
            heappush(events,(now+rng.expovariate(85942/3000000),3,0,0,0,0))
            continue
        free[j]+=1
        stats[j].append((w,now-t))
        start(j)
        if j:join(0,entry,wait)
        else:
            r=rng.random()
            if r<.1:
                stats[3].append((wait,now-entry))
                if closed:join(0,now,0.)
            else:join(1 if r<.6 else 2,entry,wait)
    result={}
    for i,s in enumerate(stats):
        v=np.array(s)
        result[str(i)]=np.r_[v.mean(0),v.std(0,ddof=1)/v.mean(0),np.mean(v[:,0]==0)]
        if i==0:
            for j in (0,1):
                result['hist'+str(j)]=np.histogram(v[:,j],np.r_[np.arange(0,201,10),np.inf])[0]/len(v)*100
    np.savez('extra'+mode+'.npz',**result)
    print(mode,result['3'])
for mode in 'CO':sim(mode)
