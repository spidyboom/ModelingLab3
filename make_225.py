"""Build two capacity sweeps. One place is one waiting customer per branch."""
from pathlib import Path
import re
root=Path(__file__).resolve().parent
out=root/'225'
out.mkdir(exist_ok=True)
base=(root/'223/P50.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
a=float(re.search(rb'T_arr +EQU ([\d.]+)',base)[1])
def busy(y,c):
    # M/M/1, c waiting places plus one in service.
    if y==1: return (c+1)/(c+2)
    if y>1: return 1-(y-1)*y**(-c-2)/(1-y**(-c-2))
    return 1-(1-y)/(1-y**(c+2))
def offered(r,c):
    lo,hi=0.,100.
    for _ in range(80):
        y=(lo+hi)/2
        if busy(y,c)<r: lo=y
        else: hi=y
    return (lo+hi)/2
for pct,caps in [(50,[1,2,4,8,12,16,24,1000]),(90,[1,2,4,8,16,32,64,128,1000])]:
    target=pct/100
    text=f'''* UIR3 2.2.5. Target busy fraction {pct} percent for each branch.
* Report order: {", ".join(map(str,caps))}, peak, peak minus one.
T_arr    EQU {a:.8f}
WaitTime TABLE M1,0,500,50
StayTime TABLE M1,500,500,50
Arrivals GENERATE (Exponential(2,0,T_arr))
         TRANSFER .30,PathA,PathB

PathA    TEST L Q$LineA,X$CapBuf,Lost
         QUEUE LineA
         TEST G Q$LineA,X$PeakBuf,TakeA
         SAVEVALUE PeakBuf,Q$LineA
TakeA    SEIZE ServerA
         DEPART LineA
         TABULATE WaitTime
         ADVANCE (Exponential(3,0,X$MeanA))
         RELEASE ServerA
         TRANSFER ,Served

PathB    TEST L Q$LineB,X$CapBuf,Lost
         QUEUE LineB
         TEST G Q$LineB,X$PeakBuf,TakeB
         SAVEVALUE PeakBuf,Q$LineB
TakeB    SEIZE ServerB
         DEPART LineB
         TABULATE WaitTime
         ADVANCE (Exponential(4,0,X$MeanB))
         RELEASE ServerB
Served   TABULATE StayTime
         TERMINATE 1
Lost     TERMINATE 1
'''
    reset='         RMULT 1729,2347,3559,4783\n'
    for c in caps:
        y=offered(target,c)
        ma,mb=[round(a*y/p,6) for p in (.7,.3)]
        assert max(abs(busy(p*b/a,c)-target) for p,b in ((.7,ma),(.3,mb)))<1e-7
        text+=f'''\n* {c} waiting places per queue
{reset}         CLEAR
         INITIAL X$CapBuf,{c}
         INITIAL X$PeakBuf,0
         INITIAL X$MeanA,{ma:.6f}
         INITIAL X$MeanB,{mb:.6f}
         START 50000
'''
        print(pct,c,ma,mb)
    # Reuse the observed maximum and the control means without changing
    # the stream seeds. Neither replay can exceed the recorded peak.
    # Use a flag to select the capacity before the first arrival is routed.
    text=text.replace('         TRANSFER .30,PathA,PathB','''         TEST NE X$Replay,0,RouteAB
         SAVEVALUE CapBuf,(X$PeakBuf-X$Replay+1)
RouteAB  TRANSFER .30,PathA,PathB''')
    text=text.replace('         INITIAL X$PeakBuf,0','         INITIAL X$PeakBuf,0\n         INITIAL X$Replay,0')
    for i in (1,2):
        text+=f'''\n* Replay {i}: preserve peak from the large-buffer run
{reset}         CLEAR OFF
         INITIAL X$Replay,{i}
         START 50000
'''
    path=out/f'Q{pct}.gps'
    path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
    assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
    assert text.count('START 50000')==len(caps)+2
