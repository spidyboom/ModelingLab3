from pathlib import Path
from math import log10, sqrt
from html import escape
import re
from read_reports import read_report

root = Path(__file__).parent
rows = []
for path in root.glob('UIR3_System1*.gpr'):
    n,start,end,a,s,l,left,p,ua,ub,u,w,sd,t,st,name = read_report(path)
    raw = path.read_bytes().decode('cp1251',errors='replace')
    q = re.findall(r'^ +LINE[AB] +(\d+) +(\d+) +(\d+) +\d+ +([\d.]+)',raw,re.M)
    assert float(start)==0 and len(q)==2 and left<=7
    m = sum(int(x[2])-int(x[1]) for x in q)
    assert s <= m <= s+2 and all(int(x[0])<=cap for x,cap in zip(q,[1,4]))
    rows.append((n,a,s,l,left,l/n,l/a,ua,ub,u,sum(float(x[3]) for x in q),float(w),float(sd),float(t),float(st),m,float(end),name))
rows.sort()
def f(x,d=3):
    return f'{x:.{d}f}'.replace('.',',') if isinstance(x,float) else escape(str(x))
def table(headers,data):
    return '<div class="scroll"><table><tr>'+''.join('<th>'+h+'</th>' for h in headers.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in data)+'</table></div>'
def chart(k,title,lo,hi,step,ref):
    def y(v): return 200-160*(v-lo)/(hi-lo)
    def x(n): return 54+432*(log10(n)-1)/3
    svg = f'<section><b>{title}</b><svg viewBox="0 0 520 240" xmlns="http://www.w3.org/2000/svg">'
    for i in range(round((hi-lo)/step)+1):
        v=lo+i*step
        svg+=f'<path d="M54 {y(v)}h432" stroke="#d9e3ed"/><text x="46" y="{y(v)+4}" text-anchor="end">{f(float(v),2 if hi<=1 else 0)}</text>'
    for n in [10,50,100,300,1000,5000,10000]:
        svg+=f'<text x="{x(n)}" y="222" text-anchor="middle">{n}</text>'
    pts=' '.join(f'{x(r[0])},{y(r[k])}' for r in rows)
    svg+=f'<path d="M54 {y(ref)}h432" stroke="#bb5820" stroke-width="2" stroke-dasharray="6 4"/><polyline points="{pts}" fill="none" stroke="#047875" stroke-width="2.5"/>'
    for r in rows:
        svg+=f'<circle cx="{x(r[0])}" cy="{y(r[k])}" r="4" fill="#047875"><title>N = {r[0]} · {f(r[k],4)}</title></circle>'
    return svg+'</svg></section>'
html = """<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 • Система 1</title>
<style>body{font:15px/1.5 system-ui;color:#19334b;max-width:1100px;margin:auto;padding:3vw}h1,h2{line-height:1.2}h2{margin-top:32px}p{max-width:90ch}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:12px}section{padding:16px;background:#f6f9fb}svg{width:100%;display:block;font-size:13px;fill:#364f66}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}td,th{text-align:right;padding:6px;border-bottom:1px solid #dbe4ea}th{background:#edf3f7}tr:last-child, tr:hover{background:#def4ef}strong{color:#047875}@media print{body{padding:0}table{font-size:10px}main{grid-template-columns:1fr 1fr}section,table{break-inside:avoid}}</style>
<strong>УИР 3　/　Часть 1　/　Опыт 2.2.1</strong><h1>Система 1. Сравнение с УИР 2</h1>
<p>Пуассоновский поток, 0,5 заявки/с. Вероятности выбора приборов 0,7 и 0,3. В очередях 1 и 4 места. Время обслуживания экспоненциальное, в среднем 10 с.</p>
<h2>Как меняются оценки с длиной прогона</h2>
<p>По горизонтали — число выходов N в логарифмической шкале. <strong>Точки — отдельные прогоны GPSS</strong>, <span style="color:#bb5820">пунктир — расчёт УИР 2</span>. Наведи курсор на точку, чтобы увидеть значение.</p><main>"""
refs=[(6,'Доля потерь среди поступивших',.5,.75,.05,.6216),(9,'Средняя загрузка двух приборов',.5,1,.1,.946089),(11,'Среднее ожидание, с',0,25,5,17.741),(13,'Среднее пребывание, с',0,40,10,27.741)]
html+=''.join(chart(*c) for c in refs)+'</main>'
html+='<h2>Сравнение при N = 10 000</h2>'+table('Показатель|УИР 2|GPSS|Отклонение',[(title,f(ref,4),f(rows[-1][k],4),f(100*(rows[-1][k]/ref-1),2)+' %') for k,title,_,_,_,ref in refs])
html+='<p>При N = 1 000, 5 000 и 10 000 средняя загрузка находится в диапазоне 0,942–0,958. Между последними двумя прогонами среднее ожидание изменилось на 6,38 %. Одного прогона каждой длины недостаточно, чтобы установить точную границу переходного режима.</p>'
html+='<h2>Баланс заявок и загрузка</h2>'+table('N|Пришло|Обслужено|Потери|Осталось|Потери / N|Потери / пришло|П1|П2|Средняя|Очередь¹',[[f(v,4 if j in (5,6,9) else 3) for j,v in enumerate(r[:11])] for r in rows])
html+='<p>N = обслужено + потеряно. Для формы 2 приведены потери / N, для сравнения с вероятностью отказа входящей заявке — потери / поступило. ¹ Сумма средних длин двух очередей. Загрузка — среднее двух UTIL.</p>'
data=[]
for i,r in enumerate(rows):
    def change(k): return f(abs(r[k]/rows[i-1][k]-1)*100,2) if i else '—'
    h=1.96*r[12]/sqrt(r[15])
    data.append([r[0],change(5),r[15],f(r[11]),change(11),f(r[12]),f(h),f(100*h/r[11],2),f(r[13]),f(r[14]),f(r[16])])
html+='<h2>Времена и разброс, с</h2>'+table('N|П, %|Начали|Ожидание|О, %|СКО ожид.|±h|Д, %|Пребывание|СКО преб.|Конец',data)
html+='<p>П и О — абсолютные относительные изменения потерь / N и среднего ожидания против предыдущей строки. Ожидание измерено у начавших обслуживание, пребывание — у завершивших его. При N = 10 завершена одна заявка, её разброс оценить нельзя.</p><p>h = 1,96 × СКО ожидания / √(число начавших обслуживание), Д = 100h / среднее ожидание. Это ориентир для 95 % при независимых наблюдениях. В очереди соседние времена ожидания зависимы, поэтому для надёжной оценки нужны независимые повторы.</p></html>'
(root/'System1.html').write_text(html,encoding='utf-8')
print(rows[-1],len(rows),html.count('<circle'))
