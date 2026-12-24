"""GPSS World 2.2.6: M/M/k with a common FIFO queue, 59 waiting places."""
from pathlib import Path
from math import sqrt
import re
root=Path(__file__).resolve().parent
out=root/'226'
out.mkdir(exist_ok=True)
base=(root/'223/P50.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
gap=float(re.search(rb'T_arr +EQU ([\d.]+)',base)[1])
cap=59
levels=(50,75,95,99)

def stationary(k,y):
    # Birth-death equilibrium. y = lambda * mean service, including lost attempts.
    weights=[1.]
    for n in range(1,k+cap+1):
        weights.append(weights[-1]*y/min(k,n))
    total=sum(weights)
    busy=sum(min(i,k)*p for i,p in enumerate(weights))/total/k
    loss=weights[-1]/total
    assert abs(k*busy-y*(1-loss))<1e-10
    length=sum(max(i-k,0)*p for i,p in enumerate(weights))/total
    return busy,loss,length

def required(k,target):
    lo,hi=0.,2*k
    for _ in range(65):
        y=(lo+hi)/2
        if stationary(k,y)[0]<target: lo=y
        else: hi=y
    return y

def plan(k):
    for series in ('A',) if k==1 else ('A','B'):
        for pct in levels:
            a=round(gap if series=='A' else gap/sqrt(k),8)
            b=round(a*required(1 if series=='A' else k,pct/100),8)
            u,loss,q=stationary(k,b/a)
            if k==1 or series=='B': assert abs(u-pct/100)<1e-8
            yield series,pct,a,b,u,loss,q*a/(1-loss)

def build(k):
    text=f'''* UIR 3 / 2.2.6. Shared queue. Time unit: second.
* A: fixed arrival and service parameters across server counts.
* B: fixed mean utilization. K1 is common to A and B.
CapBuf   EQU {cap}
SrvPool  STORAGE {k}
WaitTime TABLE M1,0,500,50
StayTime TABLE M1,500,500,50
Arrivals GENERATE (Exponential(2,0,X$GapTime)),,0
         TEST L Q$LineAll,CapBuf,Lost
         QUEUE LineAll
         ENTER SrvPool
         DEPART LineAll
         TABULATE WaitTime
         ADVANCE (Exponential(3,0,X$SvcTime))
         LEAVE SrvPool
Served   TABULATE StayTime
         TERMINATE 1
Lost     TERMINATE 1
'''
    for series,pct,a,b,u,loss,w in plan(k):
        text+=f'''
* {series}{pct} - expected utilization {u:.6f}
         INITIAL X$ModeID,{1 if series=='A' else 2}
         INITIAL X$BasePct,{pct}
         INITIAL X$GapTime,{a:.8f}
         INITIAL X$SvcTime,{b:.8f}
         RMULT 1729,2347,3559
         CLEAR OFF
         START 50000
'''
        print(k,series,pct,round(a,3),round(b,3),round(u,5),round(loss,6),round(w,2))
    path=out/f'K{k}.gps'
    path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
    parsed=path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()
    assert re.findall(r"^SrvPool +STORAGE +(\d+)$",parsed,re.M)==[str(k)]
    assert parsed==text and parsed.count('START 50000')==(4 if k==1 else 8)
if __name__=='__main__':
    for k in (1,2,3):build(k)
