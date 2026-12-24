"""Variant 2/5, closed M1. A cycle ends on the 1 -> 0 arc."""
from pathlib import Path
from math import prod
here=Path(__file__).resolve().parent
out=here/'31'
out.mkdir(exist_ok=True)
pops=[*range(1,13),16,20]
duration=3000000

def reference(m):
    # Gordon-Newell weights with visit ratios normalized per cycle.
    def norm(n):
        return sum(100**i/prod(min(h,3) for h in range(1,i+1))*25**j*6**(n-i-j)
                   for i in range(n+1) for j in range(n-i+1))
    return norm(m-1)/norm(m)

def model():
    text=f'''* UIR3 part 2. M1 closed network, variant 2/5.
* Each run ends at {duration} seconds. Throughput = DoneCycles entries / time.
CenterA  STORAGE 3
CenterB  STORAGE 1
CenterC  STORAGE 1
CycleDur TABLE M1,50,50,40

* One initial customer plus PopSize minus one copies.
SeedJob  GENERATE ,,,1
         TEST G X$PopSize,1,NewCycle
         SPLIT (X$PopSize-1)
NewCycle MARK
VisitA   QUEUE LineA
         ENTER CenterA
         DEPART LineA
         ADVANCE (Exponential(2,0,10))
         LEAVE CenterA

* One uniform draw: [0,100) cycle, [100,600) B, [600,1000) C.
         ASSIGN 1,(Uniform(1,0,1000))
         TEST L P1,100,OtherNode
DoneCycles TABULATE CycleDur
         TRANSFER ,NewCycle
OtherNode TEST L P1,600,VisitC
VisitB   QUEUE LineB
         ENTER CenterB
         DEPART LineB
         ADVANCE (Exponential(3,0,5))
         LEAVE CenterB
         TRANSFER ,VisitA
VisitC   QUEUE LineC
         ENTER CenterC
         DEPART LineC
         ADVANCE (Exponential(4,0,1.5))
         LEAVE CenterC
         TRANSFER ,VisitA

* The timer is separate from the circulating customers.
ClockEnd GENERATE {duration},,,1
         TERMINATE 1
'''
    for m in pops:
        text+=f'''
         INITIAL X$PopSize,{m}
         RMULT 1729,2347,3559,4783
         CLEAR OFF
         START 1
'''
    return text

if __name__=='__main__':
    base=(here.parent/'226/K1.gps').read_bytes()
    head=base[:base.index(b'* UIR 3')]
    text=model()
    (out/'Closed25.txt').write_bytes(text.replace('\n','\r\n').encode())
    path=out/'Closed25.gps'
    path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
    assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\r\n')==(out/'Closed25.txt').read_bytes()
    assert text.count('START 1')==len(pops) and text.count('TERMINATE')==1
    assert abs(reference(1)-1/131)<1e-12
    for m in pops: print(m,reference(m))
