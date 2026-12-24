"""Generate GPSS World models for experiment 2.2.2 from the tested System 1."""
from pathlib import Path
import re
from itertools import accumulate

root = Path(__file__).resolve().parent
out = root / '222'
out.mkdir(exist_ok=True)
base = (root/'UIR3_System1.gps').read_bytes()
head = base[:base.index(b'* UIR 3')]
src = (root/'UIR3_System1.txt').read_text()
assert base[len(head):-4].replace(b'\\par\r\n', b'\n').decode() == src
points = [10,50,100,200,300,500,1000,5000,10000]
def utilization(r):
    # r = mean service / mean interarrival; capacity includes the server.
    return sum(1-1/sum((p*r)**j for j in range(k+1))
               for p,k in [(0.7,2),(0.3,5)])/2

for pct in (10,30,50,70,90):
    lo, hi = 0., 10.
    for _ in range(70):
        mid = (lo+hi)/2
        if utilization(mid) < pct/100:
            lo = mid
        else:
            hi = mid
    for series,a,b in [('A',169.76,169.76*mid),('B',10/mid,10)]:
        name = f'{series}{pct}'
        text = src.replace('T_arr   EQU 2',f'T_arr   EQU {a:.6f}').replace('T_serv  EQU 10',f'T_serv  EQU {b:.6f}')
        text = text.replace('0,5,30',f'0,{b/2:.6f},30').replace('M1,5,5,30',f'M1,{b/2:.6f},{b/2:.6f},30')
        text += '\n* Cumulative reports: '+', '.join(map(str,points))+'\n'
        for prev,n in zip([0]+points,points):
            text += f'         START {n-prev}\n'
        path = out/(name+'.gps')
        path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
        parsed = path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()
        assert list(accumulate(map(int,re.findall(r'START (\d+)',parsed))))==points
        ta,tb = map(float,re.findall(r'T_\w+ +EQU ([\d.]+)',parsed))
        assert abs(utilization(tb/ta)-pct/100)<1e-7
        print(name,ta,tb,round(utilization(tb/ta),8))
