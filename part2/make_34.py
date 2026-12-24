from make_31 import here,model,pops
dest=here/'34'
dest.mkdir(exist_ok=True)
base=(here.parent/'226/K1.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
h=(here.parent/'224/H50.gps').read_bytes()
proc=h[h.index(b'PROCEDURE HyperSvc'):h.index(b'END;')+4].replace(b'\\par\r\n',b'\n').decode()
assert abs((20+6*2.5)/7-5)<1e-10
assert abs(2*(20**2+6*2.5**2)/7/25-1-4)<1e-10
for name,expr in [('Erlang25','Exponential(3,0,2.5)+Exponential(5,0,2.5)'),('Hyper25','HyperSvc(5,3,5)')]:
    text=model().replace('Exponential(3,0,5)',expr).replace('1729,2347,3559,4783','1729,2347,3559,4783,5903')
    if name=='Hyper25':
        text=text.replace('         INITIAL X$PopSize,1\n',proc+'\n\n         INITIAL X$PopSize,1\n')
    assert text.count('START 1')==len(pops) and text.count(expr)==1
    assert text.count('ADVANCE')==3 and text.count('PROCEDURE')==(name=='Hyper25')
    path=dest/(name+'.gps')
    path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
    assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
    print(path.name,text.count('START 1'),expr)
