from check_31 import parse,out,pops
import re
folder=out.parent/'34'
names=['Эрланг-2','Экспоненциальный','Гиперэкспоненциальный']
colors=['#04776c','#2459ac','#ae5017']
series=[]
for prefix in ['Erlang25','Closed25','HyperAlt']:
    data={}
    for path in (out if prefix=='Closed25' else folder).glob(prefix+'.*.gpr'):
        m,n,x,t,u,q,v=parse(path)
        assert m not in data
        if prefix=='HyperAlt':
            raw=path.read_bytes()
            long=int(re.search(rb'^ +20 +ADVANCE +(\d+)',raw,re.M)[1])
            short=int(re.search(rb'^SHORTB +22 +ADVANCE +(\d+)',raw,re.M)[1])
            assert abs(long/(long+short)-1/7)<.005
        data[m]=(x,t,sum(q)/x,u[1]*100,q[1],n)
    assert sorted(data)==pops
    series.append(data)
def f(v,d=3):return f'{v:.{d}f}'.replace('.',',')
if __name__=='__main__':
    for data in series:
        print(data[8],next(m for m in range(2,13) if data[m][0]/data[m-1][0]<=1.02),100*(data[8][0]/series[1][8][0]-1))
    html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3.4 · Закон обслуживания У2</title><style>body{font:16px/1.5 system-ui;color:#17364c;max-width:1120px;margin:3% auto;padding:0 3%}h1,h2{line-height:1.15}p{max-width:92ch}b{color:#04776c}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:14px}section{padding:14px;background:#f2f7fa}svg{width:100%;font:13px system-ui;fill:#19354a}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;text-align:right}td,th{padding:7px;border-bottom:1px solid #d7e4ea}th,tr.hit{background:#edf4f8}tr:hover{background:#d9f4e9}</style>
<b>УИР 3　/　Вариант 2/5　/　3.4</b><h1>Как разброс времени обслуживания в У2 влияет на замкнутую сеть</h1>
<p>В У2 среднее время обслуживания во всех сериях равно 5 с. Коэффициент вариации равен 0,707 для Эрланга второго порядка, 1 для экспоненциального закона и 2 для гиперэкспоненциального. Каждый прогон длился 3 000 000 с модельного времени.</p>
<h2>Восемь заявок в сети</h2>"""
    def table(head,rows):
        return '<div><table><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr>'+''.join(('<tr class="hit">' if r[0]==8 else '<tr>')+''.join('<td>'+str(v)+'</td>' for v in r)+'</tr>' for r in rows)+'</table></div>'
    html+=table('Закон в У2|Циклов/с|Цикл, с|Ожидание, с|Загрузка У2, %|Очередь У2',[[name,f(data[8][0],7),*[f(v) for v in data[8][1:5]]] for name,data in zip(names,series)])
    html+='<p>При гиперэкспоненциальном обслуживании очередь У2 длиннее, хотя прибор занят меньшую долю времени. Долгие обслуживания задерживают сразу несколько заявок. В замкнутой сети это сокращает число заявок, которые могут обслуживаться в остальных узлах.</p>'
    html+='　'.join(f'<strong style="color:{c}">● {n}</strong>' for n,c in zip(names,colors))+'<main>'
    for col,title,top in [(0,'Производительность, циклов/с',.032),(1,'Время цикла, с',700),(3,'Загрузка У2, %',80),(4,'Средняя очередь в У2, заявок',4)]:
        html+=f'<section><strong>{title}</strong><svg viewBox="0 0 470 256">'
        X=lambda m:56+392*(m-1)/19
        Y=lambda v:210-184*v/top
        for i in range(5):
            y=Y(i*top/4)
            html+=f'<path d="M56 {y}h392" stroke="#d1dfe6"/><text x="49" y="{y+4}" text-anchor="end">{f(i*top/4,3 if col==0 else 0)}</text>'
        for m in (1,4,8,12,16,20):html+=f'<text x="{X(m)}" y="228" text-anchor="middle">{m}</text>'
        for name,c,data in zip(names,colors,series):
            pts=' '.join(f'{X(m)},{Y(data[m][col])}' for m in pops)
            html+=f'<polyline points="{pts}" stroke="{c}" stroke-width="2" fill="none"/>'
            for m in pops:
                html+=f'<circle cx="{X(m)}" cy="{Y(data[m][col])}" r="3" fill="{c}"><title>{name} · M = {m} · {f(data[m][col],7 if not col else 3)}</title></circle>'
        html+='</svg>Число заявок в сети</section>'
    html+='</main><h2>Производительность и время цикла</h2>'
    html+=table('M|Эрл., цикл/с|Эксп., цикл/с|Гипер., цикл/с|Эрл., с|Эксп., с|Гипер., с',[[m,*[f(data[m][j],7 if j==0 else 3) for j in (0,1) for data in series]] for m in pops])
    html+='<p>Первый прирост производительности не более 2 % при добавлении одной заявки наблюдался при M = 8 для Эрланга и экспоненциального закона, при M = 9 для гиперэкспоненциального. Ожидание за цикл оценено по закону Литтла через сумму средних длин очередей.</p></html>'
    (folder/'results.html').write_text(html,encoding='utf-8')
