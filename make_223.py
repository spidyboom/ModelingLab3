"""Run with .venv/bin/python LB3/make_223.py. Time in seconds."""
from pathlib import Path
from math import factorial
import numpy as np
root=Path(__file__).resolve().parent
out=root/'223'
out.mkdir(exist_ok=True)
numbers=(root.parent/'LB1/file.txt').read_text().replace(',','.').split()[:300]
trace=np.array(numbers,float)
assert len(trace)==300 and min(trace)>0 and round(trace.mean(),2)==169.76
a=trace.mean()
(out/'numbers.txt').write_bytes(('\r\n'.join(numbers)+'\r\n').encode())
base=(root/'UIR3_System1.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
src=(root/'UIR3_System1.txt').read_text()
# At each global arrival, route to this branch with probability p. During
# the next gap, potential exponential completions form a Poisson process.
def busy(kind,b,p,k):
    route=np.eye(k+1)*(1-p)
    for i in range(k+1): route[i,min(i+1,k)]+=p
    z=trace/b if kind=='T' else np.array([a/b])
    trans=np.zeros((len(z),k+1,k+1))
    for d in range(k):
        if kind=='T': prob=np.exp(-z)*z**d/factorial(d)
        else:
            shape=1 if kind=='P' else 2
            prob=(shape/(shape+z))**shape*(z/(shape+z))**d*(1 if shape==1 else d+1)
        for i in range(d+1,k+1): trans[:,i,i-d]=prob
    trans[:,:,0]=1-trans.sum(axis=2)
    step=route@trans
    # Distribution just before each arrival, averaged over the cycle.
    prod=np.eye(k+1)
    acc=np.zeros_like(prod)
    for m in step:
        acc+=prod
        prod=prod@m
    mat=prod.T-np.eye(k+1)
    mat[-1]=1
    initial=np.linalg.solve(mat,np.eye(k+1)[-1])
    assert np.allclose(initial@prod,initial)
    full=(initial@acc)[-1]/len(z)
    return p*(1-full)*b/a
def util(kind,b):
    return (busy(kind,b,.7,2)+busy(kind,b,.3,5))/2

# Adapt the supplied GPSS template. Read each line once and cache it.
decl='''FilePosition MATRIX ,1,1
TraceData MATRIX ,300,1
'''
proc='''PROCEDURE NextGap(FileName) BEGIN
    TEMPORARY FileId, OpenError, CloseError, LineFromFile, Pos;
    Pos = FilePosition[1,1] + 1;
    if (Pos > 300) then Pos = 1;
    FilePosition[1,1] = Pos;
    if (TraceData[Pos,1] > 0) then return TraceData[Pos,1];
    FileId = 1;
    OpenError = open(FileId,FileName);
    if (OpenError /= 0) then return -1;
    seek(FileId,Pos);
    LineFromFile = read(FileId);
    CloseError = close(FileId);
    if (LineFromFile = "") then return -1;
    TraceData[Pos,1] = value(LineFromFile);
    return TraceData[Pos,1];
END;
'''
for kind,gen in [('T','(NextGap("numbers.txt"))'),('E','(Exponential(31,0,T_arr/2)+Exponential(125,0,T_arr/2))'),('P','(Exponential(20,0,T_arr))')]:
    for pct in (50,75,95,99):
        lo,hi=0,30*a
        for _ in range(40):
            b=(lo+hi)/2
            if util(kind,b)<pct/100: lo=b
            else: hi=b
        b=round(b,6)
        assert abs(util(kind,b)-pct/100)<1e-7
        if kind=='P':
            assert abs(1-sum(1/sum((p*b/a)**j for j in range(k+1)) for p,k in [(.7,2),(.3,5)])/2-pct/100)<1e-7
        name=kind+str(pct)
        text=src.replace('T_arr   EQU 2',f'T_arr   EQU {a:.8f}').replace('T_serv  EQU 10',f'T_serv  EQU {b:.6f}')
        text=text.replace('0,5,30',f'0,{b/2:.4f},30').replace('M1,5,5,30',f'M1,{b/2:.4f},{b/2:.4f},30')
        text=text.replace('(Exponential(20,0,T_arr))',gen)
        if kind=='T': text=text.replace('Arrivals GENERATE',decl+'Arrivals GENERATE')+'\n'+proc
        text+='\n         START 50000\n'
        path=out/(name+'.gps')
        path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
        assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
        print(name,b)
