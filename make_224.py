"""Calibrate M/PH/1/K branches and generate GPSS World models for 2.2.4."""
from pathlib import Path
import re
import numpy as np

root=Path(__file__).resolve().parent
out=root/'224'
out.mkdir(exist_ok=True)
a=float(re.search(rb'T_arr +EQU ([\d.]+)',(root/'223/P50.gps').read_bytes())[1])

def busy(kind,b,route,k):
    # State (jobs including service, current phase), or idle.
    states=[(0,0)]+[(n,i) for n in range(1,k+1) for i in (1,2)]
    g=np.zeros((len(states),len(states)))
    mix=[(1,1/7),(2,6/7)] if kind=='H' else [(1,1.)]
    for j,(n,i) in enumerate(states):
        def add(state,rate):
            g[j,states.index(state)]+=rate
            g[j,j]-=rate
        if not n:
            for phase,p in mix: add((1,phase),p*route/a)
            continue
        if n<k: add((n+1,i),route/a)
        if kind=='E' and i==1:
            add((n,2),2/b)
            continue
        mu=(1/4 if kind=='H' and i==1 else 1 if kind=='P' else 2)/b
        if n==1: add((0,0),mu)
        else:
            for phase,p in mix: add((n-1,phase),mu*p)
    m=g.T.copy()
    m[-1]=1
    pi=np.linalg.solve(m,np.eye(len(states))[-1])
    assert min(pi)>-1e-9 and np.allclose(pi@g,0)
    assert abs((1-pi[0])-b*route/a*(1-sum(pi[-2:])))<1e-8
    return 1-pi[0]

def util(kind,b):
    return (busy(kind,b,.7,2)+busy(kind,b,.3,5))/2

for pct in (50,75,95,99):
    base=(root/f'223/P{pct}.gps').read_bytes()
    old=float(re.search(rb'T_serv +EQU ([\d.]+)',base)[1])
    assert abs(util('P',old)-pct/100)<1e-7
    for kind in ('E','H'):
        lo,hi=0,100*a
        for _ in range(45):
            b=(lo+hi)/2
            if util(kind,b)<pct/100: lo=b
            else: hi=b
        b=round(b,6)
        assert abs(util(kind,b)-pct/100)<1e-7
        head=base[:base.index(b'* UIR 3')]
        text=base[len(head):-4].replace(b'\\par\r\n',b'\n').decode()
        text=text.replace(f'{old:.6f}',f'{b:.6f}').replace(f'{old/2:.4f}',f'{b/2:.4f}')
        for stream in [553,554]:
            expr=(f'Exponential({stream},0,T_serv/2)+Exponential({stream+10},0,T_serv/2)'
                  if kind=='E' else f'HyperSvc({stream+10},{stream},T_serv)')
            text=text.replace(f'Exponential({stream},0,T_serv)',expr)
        if kind=='H':
            text=text.replace('         START 50000','''PROCEDURE HyperSvc(ChoiceStream,TimeStream,AvgTime) BEGIN
    if (Uniform(ChoiceStream,0,1) < 0.142857143) then
        return Exponential(TimeStream,0,AvgTime/0.25);
    else return Exponential(TimeStream,0,AvgTime/2);
END;

         START 50000''')
        assert text.count('ADVANCE')==2 and text.count('START 50000')==1
        assert text.count('HyperSvc(')==(3 if kind=='H' else 0)
        assert text.count('T_serv/2')==(4 if kind=='E' else 0)
        target=out/f'{kind}{pct}.gps'
        target.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
        print(target.name,b,util(kind,b))
