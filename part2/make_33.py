from check_31 import parse,out
from make_31 import model
dest=out.parent/'33'
dest.mkdir(exist_ok=True)
base=(out.parent.parent/'226/K1.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
m,_,x,*_=parse(next(out.glob('Closed25.*.8.gpr')))
assert m==8 and x<.03
src=model()
text='* UIR 3. 3.3. Open M1, variant 2/5. Original nodes.\n'+src[src.index('CenterA'):src.index('* One initial')]
text+='Arrivals GENERATE (Exponential(5,0,X$GapTime)),,0\n'
text+=src[src.index('VisitA   QUEUE'):src.index('* The timer')].replace('TRANSFER ,NewCycle','TERMINATE').replace('100) cycle','100) exit')
text+='ClockEnd GENERATE 3000000,,,1\n         TERMINATE 1\n'
for j,rate in enumerate([x,.024,.0255,.027,.0285],1):
    text+=f'''
* Run {j}. Arrival rate {rate:.10f} per second.
         INITIAL X$RunNum,{j}
         INITIAL X$GapTime,{1/rate:.10f}
         RMULT 1729,2347,3559,4783,5903
         CLEAR OFF
         START 1
'''
    print(j,rate,rate/.03)
assert 'NewCycle' not in text and text.count('TERMINATE')==2 and text.count('START 1')==5
path=dest/'Open25.gps'
path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
(dest/'Open25.txt').write_bytes(text.replace('\n','\r\n').encode())
