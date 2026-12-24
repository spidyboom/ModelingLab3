from check_34 import series,folder
dest=folder.parent/'35'
dest.mkdir(exist_ok=True)
base=(folder.parent/'33/Open25.txt').read_text().split('* Run 1.')[0]
for letter,src,data in [('E','Erlang25',series[0]),('H','HyperAlt',series[2])]:
    blob=(folder/(src+'.gps')).read_bytes()
    head=blob[:blob.index(b'* UIR3')]
    body=blob[len(head):-4].replace(b'\\par\r\n',b'\n').decode()
    node=body[body.index('VisitB   QUEUE'):body.index('VisitC   QUEUE')]
    rate=data[8][0]
    gap=1/rate
    for kind in ['P','D']:
        gen=f'(Exponential(5,0,{gap:.10f}))' if kind=='P' else f'{gap:.10f}'
        text=base[:base.index('VisitB   QUEUE')]+node+base[base.index('VisitC   QUEUE'):]
        text=text.replace('3.3. Open M1, variant 2/5. Original nodes.',f'3.5. Open M1, variant 2/5. {letter}{kind}.').replace('(Exponential(5,0,X$GapTime)),,0',gen+',,0')
        text=text.replace('Exponential(5,0,2.5)','Exponential(6,0,2.5)').replace('Uniform(5,0,7)','Uniform(6,0,7)')
        text+=f'''         INITIAL X$GapTime,{gap:.10f}
         RMULT 1729,2347,3559,4783,5903,6211
         CLEAR OFF
         START 1
'''
        assert text.count('START 1')==1 and text.count('TERMINATE')==2 and text.count('LEAVE CenterB')==1
        assert text.count('Exponential(5,')==(kind=='P') and 'PROCEDURE' not in text
        assert abs(1/round(gap,10)-rate)<1e-11
        path=dest/(letter+kind+'.gps')
        path.write_bytes(head+text.replace('\n','\\par\r\n').encode()+b'}\r\n\0')
        assert path.read_bytes()[len(head):-4].replace(b'\\par\r\n',b'\n').decode()==text
        print(path.name,rate,gap)
