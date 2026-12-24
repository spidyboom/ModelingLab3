"""Split the non-PLUS model into independent runs. Keep original models intact."""
from make_31 import here,pops
import re
root=here/'34'
dest=root/'single'
dest.mkdir(exist_ok=True)
blob=(root/'HyperAlt.gps').read_bytes()
head=blob[:blob.index(b'* UIR3')]
source=blob[len(head):-4].replace(b'\\par\r\n',b'\n').decode()
body, *runs=source.split('         INITIAL X$PopSize,')
assert len(runs)==len(pops)
def write(name,text):
    assert 'PROCEDURE' not in text and 'HyperSvc' not in text
    data=head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0'
    (dest/(name+'.gps')).write_bytes(data)
    (dest/(name+'.txt')).write_bytes(text.replace('\n','\r\n').encode())
    assert (dest/(name+'.gps')).read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
for m,run in zip(pops,runs):
    assert int(run.splitlines()[0])==m
    src=body+'         INITIAL X$PopSize,'+run
    assert src.count('START 1')==1 and src.count('CLEAR OFF')==1
    write(f'H{m:02}',src)
    if m==1:
        test=src.replace('3000000','30000')
        write('TestH',test)
        lite=src.replace('CycleDur TABLE M1,50,50,40\n','').replace('DoneCycles TABULATE CycleDur','DoneCycles MARK')
        write('LiteH01',lite)
write('RestH',body+''.join('         INITIAL X$PopSize,'+run for run in runs[1:]))
print('files verified',len(list(dest.glob('*.gps'))))
