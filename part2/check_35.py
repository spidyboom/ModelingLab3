from check_34 import series,folder
from make_31 import duration
import re
folder=folder.parent/'35'
closed={'E':series[0][8],'H':series[2][8]}
def read_open(p):
    b=p.read_bytes()
    s=b[b.index(b'{\\rtf'):].decode('cp1251').replace('\\par\r\n','\n')
    def row(name):
        return next(l.split() for l in s.splitlines() if l.strip().startswith(name+' ') and len(l.split())>=3)
    start,end=map(float,re.search(r'START TIME[^\n]*\n\s*([\d.]+)\s+([\d.]+)',s).groups())
    assert start==0 and end==duration
    j=p.name.split('.')[0]
    rate=closed[j[0]][0]
    assert abs(float(row('GAPTIME')[2])-1/rate)<.00051
    a,d=[int(row(k)[3]) for k in ('ARRIVALS','DONECYCLES')]
    servers=[row('CENTER'+i) for i in 'ABC']
    lines=[row('LINE'+i) for i in 'ABC']
    assert [int(v[1]) for v in servers]==[3,1,1]
    assert a-d==sum(int(v[1])-int(v[2])+int(v[10]) for v in servers)
    assert all(int(r[3])==int(row('VISIT'+k)[3]) for r,k in zip(lines,'ABC'))
    util=[float(v[8]) for v in servers]
    queues=[float(v[5]) for v in lines]
    pop=sum(queues)+sum(float(v[7]) for v in servers)
    stay=float(row('CYCLEDUR')[1])
    assert abs(pop/(d/end*stay)-1)<.01
    return j,rate,a/end,d/end,stay,sum(queues)/(d/end),pop,util,queues,a,d
def fmt(v,d=3):return f'{v:.{d}f}'.replace('.',',')
rows={}
for p in folder.glob('*.gpr'):
    key,rate,arrival,departure,stay,wait,pop,util,queues,a,d=read_open(p)
    assert key not in rows and abs(arrival/rate-1)<.005
    source=(folder/(key+'.gps')).read_bytes()
    gen=re.search(rb'Arrivals GENERATE ([^\\]+)',source)[1]
    assert (b'Exponential' in gen)==(key[1]=='P')
    assert (b'ShortB' in source)==(key[0]=='H')
    rows[key]=(stay,wait,pop,util,queues,a,d,rate)
    print(key,stay,wait,pop,arrival,departure)
assert set(rows)=={'EP','ED','HP','HD'}
def f(x,n=3):return f'{x:.{n}f}'.replace('.',',')
def table(head,body):
    return '<div><table><tr>'+''.join('<th>'+s+'</th>' for s in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in row)+'</tr>' for row in body)+'</table></div>'
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 · 3.5</title>
<style>body{font:16px/1.5 system-ui;color:#17364c;max-width:1100px;margin:3% auto;padding:0 3%}h1,h2{line-height:1.16}p{max-width:95ch}b{color:#04776c}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px}section{padding:16px;background:#f2f7fa}article{margin-top:12px;font-size:14px}span{float:right;font-weight:600}i{display:block;margin-top:4px;height:9px}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;text-align:right}td,th{padding:8px;border-bottom:1px solid #d7e4ea}th{background:#edf4f8}tr:hover{background:#d9f4e9}td:first-child,th:first-child{text-align:left}</style>
<b>УИР 3　/　Вариант 2/5　/　3.5</b><h1>При регулярном поступлении заявок очередь в первом узле короче</h1>
<p>В каждой паре интенсивность входа задана по производительности замкнутой сети при восьми заявках. P — простейший поток с экспоненциальными интервалами, D — детерминированный поток с постоянным интервалом. В У2 среднее обслуживание занимает 5 с. Каждый прогон длился 3 000 000 с.</p>"""
for k,title in [('E','Эрланг второго порядка'),('H','Гиперэкспоненциальное обслуживание')]:
    x,t,w,u,q,n=closed[k]
    p,d=rows[k+'P'],rows[k+'D']
    print(k,100*(1-d[0]/p[0]),100*(1-d[1]/p[1]))
    html+=f'<h2>{title} в У2</h2><p>Заданный вход — {f(x,7)} заявки/с. При постоянном интервале {f(1/x)} с среднее пребывание сократилось на {f(100*(1-d[0]/p[0]),1)} %, а ожидание — на {f(100*(1-d[1]/p[1]),1)} % относительно простейшего потока.</p><main>'
    labels=['Замкнутая, M = 8',k+'P · Простейший',k+'D · Детерминированный']
    for heading,values in [('Цикл или пребывание, с',[t,p[0],d[0]]),('Суммарное ожидание, с',[w,p[1],d[1]])]:
        html+='<section><strong>'+heading+'</strong>'
        for name,v,c in zip(labels,values,['#566983','#225b9a','#00786c']):
            html+=f'<article>{name}<span>{f(v)}</span><i style="width:{100*v/1250}%;background:{c}"></i></article>'
        html+='</section>'
    html+='</main>'+table('Сеть и вход|Заявок в сети|Загрузка У2, %|Очередь У2|Время в сети, с|Ожидание, с',[[labels[0],8,f(u,1),f(q),f(t),f(w)]]+[[name,f(r[2]),f(r[3][1]*100,1),f(r[4][1]),f(r[0]),f(r[1])] for name,r in zip(labels[1:],[p,d])])
html+='<h2>Проверка входа и выхода</h2>'+table('Модель|Вход задан|Вход факт.|Выход факт.|Пришло|Вышло|Осталось|У1, %|Очередь У1',[[k,f(r[7],7),f(r[5]/duration,7),f(r[6]/duration,7),r[5],r[6],r[5]-r[6],f(r[3][0]*100,1),f(r[4][0])] for k,r in sorted(rows.items())])
html+='<p>Интенсивности указаны в заявках в секунду. Время пребывания взято из CYCLEDUR, ожидание оценено по закону Литтла как сумма средних длин очередей, делённая на фактический выход. При сравнении E и H различаются и закон обслуживания, и входная интенсивность. Эффект регулярности поступлений оценивается внутри каждой пары. Для каждого режима выполнен один прогон.</p></html>'
(folder/'results.html').write_text(html,encoding='utf-8')
