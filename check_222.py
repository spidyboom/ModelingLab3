from read_reports import read_report
from collections import namedtuple
from pathlib import Path
from math import log10
import re

folder=Path(__file__).resolve().parent/'222'
Row=namedtuple('Row','n start end arrivals served lost left loss ua ub u wait sd stay st file')
points=[10,50,100,200,300,500,1000,5000,10000]
loads=[10,30,50,70,90]
data={}
for pct in loads:
    for letter in 'AB':
        name=letter+str(pct)
        a,b=map(float,re.findall(rb'T_\w+ +EQU ([\d.]+)',(folder/(name+'.gps')).read_bytes()))
        rows=[]
        for path in sorted(folder.glob(name+'.*.gpr')):
            v=Row(*read_report(path))
            raw=path.read_bytes().decode('cp1251',errors='replace')
            for key,value in [('T_ARR',a),('T_SERV',b)]:
                assert abs(float(re.search(r'^ +'+key+r' +([\d.]+)',raw,re.M)[1])-value)<.00051,path
            assert float(v.start)==0 and 0<=v.left<=7
            if rows:
                prev=rows[-1]
                assert float(v.end)>float(prev.end) and v.served>=prev.served and v.lost>=prev.lost
            rows.append(v)
        assert [v.n for v in rows]==points
        q=loss=0
        for p,k in [(.7,2),(.3,5)]:
            r=b/a*p
            z=sum(r**i for i in range(k+1))
            q+=sum((i-1)*r**i for i in range(2,k+1))/z
            loss+=p*r**k/z
        w=q*a/(1-loss)
        tests=[lambda v:abs(v.u-pct/100)<=.01000001,lambda v:abs(v.lost/v.arrivals-loss)<=.01,lambda v:abs(float(v.wait)/w-1)<=.05]
        def since(test):
            return next((v.n for i,v in enumerate(rows[:-1]) if all(test(t) for t in rows[i:])), '—')
        thresholds=[since(test) for test in tests]
        print(name,thresholds,round(w,3),rows[-1].u)
        data[name]=(rows,w,thresholds,b)
    for x,y in zip(data['A'+str(pct)][0],data['B'+str(pct)][0]):
        assert x[3:11]==y[3:11], (x,y)
def f(v,d=3):
    return (f'{v:.{d}f}' if type(v)==float else str(v)).replace('.',',')
def table(head,rows):
    return '<div><table><tr>'+''.join('<th>'+h+'</th>' for h in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+f(v)+'</td>' for v in row)+'</tr>' for row in rows)+'</table></div>'
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 · 2.2.2</title>
<style>body{margin:3% auto;max-width:1080px;padding:0 3%;font:16px/1.45 system-ui;color:#15334a}p{max-width:88ch}h1,h2{line-height:1.2}h2{margin-top:36px}b{color:#00766d}div{overflow:auto}table{width:100%;border-collapse:collapse;font-size:14px;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:7px;border-bottom:1px solid #d8e1e7}th{background:#ecf3f7}tr:hover{background:#e0f7f1}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:12px}section{background:#f4f8fa;padding:14px}svg{width:100%;font:13px system-ui;fill:#254156}summary{cursor:pointer;padding:12px 0;font-weight:600}small{color:#526478}@media print{section,table{break-inside:avoid}}</style>
<b>УИР 3　/　2.2.2　/　Система 1</b><h1>Как меняются оценки при росте нагрузки</h1>
<p>10 запусков, в каждом 9 накопительных отчётов. В серии A фиксирован интервал 169,76 с, в серии B — обслуживание 10 с. При одинаковой целевой загрузке отношение этих времён сохраняется. В 45 парах отчётов совпали потери, число поступивших и обслуженных заявок и загрузка обоих приборов с точностью отчёта.</p>
<h2>Итоги при 10 000 выходов</h2>"""
summary=[]
for pct in loads:
    a=data['A'+str(pct)][0][-1]
    b=data['B'+str(pct)][0][-1]
    summary.append([pct/100,f(a.u,4),f(100*a.u-pct,2),a.lost,f(a.lost/a.arrivals*100,2),a.wait,b.wait,a.stay,b.stay])
html+=table('Цель|Загрузка|Δ, п. п.|Потери|% поступивших|Ожид. A, с|Ожид. B, с|Преб. A, с|Преб. B, с',summary)
colors=['#1766ac','#008472','#9351a4','#c6571d','#96364c']
html+='<h2>Динамика оценок</h2><p>Целевая загрузка　'+ '　'.join(f'<strong style="color:{c}">● {p}%</strong>' for p,c in zip(loads,colors))+'</p><main>'
for title,fun,top in [('Средняя загрузка',lambda v,n:v.u,1),('Потери среди поступивших, %',lambda v,n:100*v.lost/v.arrivals,80),('Среднее ожидание A, с',lambda v,n:float(v.wait),1600),('Среднее ожидание B, с',lambda v,n:float(v.wait),24)]:
    letter='B' if ' B,' in title else 'A'
    html+=f'<section><b>{title}</b><svg viewBox="0 0 520 255">'
    def x(n):return 55+143*log10(n/10)
    for j in range(5):
        y=210-j*46
        html+=f'<path d="M55 {y}h429" stroke="#d3dfe5"/><text x="47" y="{y+4}" text-anchor="end">{f(j*top/4,2 if top==1 else 0)}</text>'
    for n in [10,50,100,300,1000,5000,10000]:
        html+=f'<text x="{x(n)}" y="233" text-anchor="middle">{n}</text>'
    for pct,c in zip(loads,colors):
        name=letter+str(pct)
        pts=[(v.n,fun(v,name)) for v in data[name][0]]
        assert max(y for n,y in pts)<=top,pts
        line=' '.join(f'{x(n)},{210-184*y/top}' for n,y in pts)
        html+=f'<polyline points="{line}" stroke="{c}" stroke-width="2" fill="none"/>'
        for n,y in pts:
            html+=f'<circle cx="{x(n)}" cy="{210-184*y/top}" r="3.5" fill="{c}"><title>{name} · N = {n} · {f(y,4)}</title></circle>'
    html+='</svg></section>'
html+='''</main><small>По горизонтали — число выходов N в логарифмическом масштабе. Загрузка и потери одинаковы для A и B. Наведи курсор на точку для просмотра значения.</small>
<h2>Когда оценки приблизились к расчётным значениям</h2>
<p>Указана первая точка, с которой оценка оставалась в пределах допуска до конца серии, минимум две точки подряд. Для загрузки и доли потерь принят допуск ±1 процентный пункт, для ожидания — ±5 % от расчётного среднего. Прочерк означает, что устойчивость не подтверждена. Это выбранный критерий точности накопленных оценок. Он не определяет момент окончания переходного процесса по одной траектории.</p>'''
html+=table('Загрузка|N по загрузке|N по потерям|N по ожиданию|Расчёт ожидания A, с|Расчёт ожидания B, с',[[p/100,*data['A'+str(p)][2],data['A'+str(p)][1],data['B'+str(p)][1]] for p in loads])
html+='''<p>Расчёт для каждой ветви использует вероятности состояний, пропорциональные (p·b/a)ⁱ, где i от 0 до 2 или от 0 до 5. Потери — взвешенная по маршрутам вероятность заполнения. Среднее ожидание равно суммарной средней длине очередей, делённой на интенсивность принятых заявок.</p>
<h2>Все контрольные точки</h2><p>В таблицах приведены общие счётчики каждой пары. N = обслужено + потеряно. Доля потерь среди поступивших учитывает все входы, в том числе оставшиеся в системе.</p>'''
for p in loads:
    html+=f'<details><summary>A{p} и B{p} · загрузка {p}%</summary>'
    html+=table('N|Вход|Обслужено|Потери|Потери / N|П1|П2|Средняя|Ожид. A|Ожид. B|Преб. A|Преб. B',[[a.n,a.arrivals,a.served,a.lost,f(a.lost/a.n,4),a.ua,a.ub,f(a.u,4),a.wait,b.wait,a.stay,b.stay] for a,b in zip(data['A'+str(p)][0],data['B'+str(p)][0])])
    html+='</details>'
(folder/'results.html').write_text(html+'</html>',encoding='utf-8')
