from pathlib import Path
from decimal import Decimal
import re
from read_reports import read_report
d=Path(__file__).resolve().parent/'223'
trace=list(map(Decimal,(d/'numbers.txt').read_text().split()))
assert len(trace)==300
data={}
loads=[50,75,95,99]
for p in sorted(d.glob('*.gpr')):
    key=p.name.split('.')[0]
    r=read_report(p)
    n,start,end,a,s,l,left,loss,ua,ub,u,w,sd,t,st,file=r
    raw=p.read_bytes().decode('cp1251',errors='replace')
    model=(d/(key+'.gps')).read_bytes()
    b=float(re.search(rb'T_serv +EQU ([\d.]+)',model)[1])
    for label,expected in [('T_ARR',float(sum(trace)/300)),('T_SERV',b)]:
        assert abs(float(re.search('^ +'+label+r' +([\d.]+)',raw,re.M)[1])-expected)<.00051,file
    assert n==50000 and float(start)==0 and 0<=left<=7 and abs(u-int(key[1:])/100)<.005,file
    if key.startswith('T'):
        cycles,rem=divmod(a+1,300)
        next_time=cycles*sum(trace)+sum(trace[:rem])
        reported=Decimal(re.search(r'^ +\d+ +0 +([\d.]+) +\d+ +0 +1\\par',raw.split('FEC XN')[-1],re.M)[1])
        assert next_time==reported and next_time-trace[(a)%300]<=Decimal(end)<=next_time,file
    if key in data:
        assert r[:-1]==data[key][0][:-1]
        print('duplicate',file)
        continue
    data[key]=(r,b)
assert set(data)=={k+str(n) for n in loads for k in 'TEP'}
def metric(k,i):
    r=data[k][0]
    return (100*r[5]/r[3],float(r[11]),float(r[13]))[i]
def fmt(x,digits=2):return f'{x:.{digits}f}'.replace('.',',')
for i in range(3):
    for kind in 'EP':
        print(i,kind,[(round(metric(kind+str(j),i)-metric('T'+str(j),i),4) if not i else round(100*(metric(kind+str(j),i)/metric('T'+str(j),i)-1),4)) for j in loads])
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 · Входной поток</title>
<style>body{font:16px/1.5 system-ui;color:#17324a;max-width:1100px;margin:auto;padding:3%}h1,h2{line-height:1.2}p{max-width:92ch}strong{color:#08766e}section{margin:18px 0;padding:16px;background:#f3f7fa}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:8px}article{margin:12px 0}small{color:#486178}summary{font-weight:bold}svg{width:100%;font:14px system-ui;fill:#17324a}div{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px;font-variant-numeric:tabular-nums}td,th{padding:6px;text-align:right;border-bottom:1px solid #d9e3e9}th,tr:nth-child(3n+1){background:#eff5f7}tr:hover{background:#e3f5ef}section,tr{break-inside:avoid}</style>
<strong>УИР 3　/　Часть 1　/　2.2.3</strong><h1>Как входной поток влияет на потери и задержки</h1>
<p>При всех четырёх загрузках распределение Эрланга второго порядка дало близкие к трассе результаты. При простейшем потоке потери выше на 3,08–4,16 процентного пункта, ожидание дольше на 12–20 %.</p>
<p>Средний интервал задан равным 169,7624 с. Для каждой модели среднее время экспоненциального обслуживания подобрано отдельно. Сравнение показывает различия при близкой занятости приборов. Время обслуживания тоже влияет на результат.</p>"""
colors=['#12649a','#00836c','#bb521e']
html+=''.join(f'<b style="color:{c}">● {label}　</b>' for c,label in zip(colors,['T · Трасса','E · Эрланг-2','P · Простейший']))+'<main>'
for i,title in enumerate(['Потери среди поступивших, %','Среднее ожидание, с','Среднее пребывание, с']):
    html+=f'<section><b>{title}</b><svg viewBox="0 0 480 330">'
    for j,pct in enumerate(loads):
        vals=[metric(k+str(pct),i) for k in 'TEP']
        y=14+j*80
        html+=f'<text x="0" y="{y+34}">{pct}%</text>'
        for h,v in enumerate(vals):
            size=305*v/max(vals)
            html+=f'<rect x="48" y="{y+20*h}" width="{size}" height="14" fill="{colors[h]}"/><text x="{56+size}" y="{y+12+20*h}">{fmt(v)}</text>'
    html+='</svg><small>В каждой группе свой масштаб. Сравнивай длину полос внутри одной загрузки.</small></section>'
html+='''<section><b>Как читать результаты</b><p>Слева указана целевая загрузка. Фактическая загрузка равна среднему двух UTIL и отличается от цели максимум на 0,15 п. п.</p><p>В каждой модели 50 000 выходов. Вероятность потери оценена по всем поступившим заявкам. Для формы 2 отдельно приведены потери на 50 000 выходов.</p><p>В двух отчётах T95 совпали все извлечённые показатели. В сводке учтён один результат. Повтор не даёт независимой оценки разброса.</p></section></main>'''
for title,head in [('Баланс и загрузка','Модель|Поступило|Обслужено|Потери|Осталось|Потери / вход, %|Потери / N, %|П1|П2|Средняя'),('Время в секундах','Модель|Задано обслуживание|Ожидание|СКО ожидания|Пребывание|СКО пребывания')]:
    html+=f'<h2>{title}</h2><div><table><tr>'+''.join('<th>'+x+'</th>' for x in head.split('|'))+'</tr>'
    for pct in loads:
        for k in 'TEP':
            key=k+str(pct)
            (n,start,end,a,s,l,left,loss,ua,ub,u,w,sd,t,st,file),b=data[key]
            cells=[a,s,l,left,fmt(100*l/a,3),fmt(100*l/n,3),fmt(ua,3),fmt(ub,3),fmt(u,4)] if title.startswith('Б') else [fmt(x,3) for x in map(float,[b,w,sd,t,st])]
            html+='<tr><td>'+key+'</td>'+''.join(f'<td>{x}</td>' for x in cells)+'</tr>'
    html+='</table></div>'
(d/'results.html').write_text(html+'</html>',encoding='utf-8')
