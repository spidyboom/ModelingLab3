from make_31 import here, out, model
dest=here/'32'
dest.mkdir(exist_ok=True)
base=(here.parent/'226/K1.gps').read_bytes()
head=base[:base.index(b'* UIR 3')]
text=model().split('         INITIAL X$PopSize,1\n')[0].replace('part 2.', 'part 2 / 3.2.')
text+='''         INITIAL X$PopSize,8
         RMULT 1729,2347,3559,4783
         CLEAR OFF
         START 1
'''
for name,k,b in [('Fast8',3,6),('More8',5,10)]:
    src=text.replace('CenterA  STORAGE 3',f'CenterA  STORAGE {k}').replace('Exponential(2,0,10)',f'Exponential(2,0,{b})')
    path=dest/(name+'.gps')
    path.write_bytes(head+src.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
    assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==src
    assert src.count('START 1')==1 and k/b==.5
