from make_31 import here,model,pops
head=(here/'34/Hyper25.gps').read_bytes().split(b'* UIR3 part 2.')[0]
assert head.endswith(b' ')
src=model().replace('1729,2347,3559,4783','1729,2347,3559,4783,5903')
src=src.replace('         ADVANCE (Exponential(3,0,5))\n         LEAVE CenterB','''         ASSIGN 2,(Uniform(5,0,7))
         TEST L P2,1,ShortB
         ADVANCE (Exponential(3,0,20))
         TRANSFER ,FreeB
ShortB   ADVANCE (Exponential(3,0,2.5))
FreeB    LEAVE CenterB''')
assert src.count('START 1')==len(pops) and src.count('LEAVE CenterB')==1 and 'ShortB' in src
path=here/'34/HyperAlt.gps'
path.write_bytes(head+src.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==src
