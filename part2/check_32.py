from check_31 import parse,out
from math import prod
folder=out.parent/'32'
def fmt(x,n=3): return f'{x:.{n}f}'.replace('.',',')
labels=['Исходная сеть','Ускорение У1','Пять приборов в У1']
colors=['#536582','#007a72','#ad501e']
rows=[]
for d,key,k,b in [(out,'Closed25.*.8.gpr',3,10),(folder,'Fast8.*.gpr',3,6),(folder,'More8.*.gpr',5,10)]:
    p,=d.glob(key)
    m,n,x,t,u,q,v=parse(p)
    assert m==8
    def norm(m):
        return sum((10*b)**i/prod(min(j,k) for j in range(1,i+1))*25**h*6**(m-i-h) for i in range(m+1) for h in range(m-i+1))
    theory=norm(7)/norm(8)
    assert abs(x/theory-1)<.01
    rows.append([n,x,t,sum(q)/x,*[100*i for i in u],*q,theory])
    print(p.name,x,theory)
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 · 3.2</title>
<style>body{font:16px/1.5 system-ui;color:#17364c;max-width:1050px;padding:3%;margin:auto}h1,h2{line-height:1.2}p{max-width:90ch}b{color:#007a72}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:14px}section{padding:16px;background:#f2f7fa}article{padding:6px 0;font-size:14px}span{float:right;font-weight:600}i{display:block;height:8px;margin-top:4px}div{overflow:auto}table{width:100%;border-collapse:collapse;text-align:right;white-space:nowrap}td,th{padding:7px;border-bottom:1px solid #dae3e8}td:first-child,th:first-child{text-align:left}th{background:#edf4f7}</style>
<b>УИР 3　/　Вариант 2/5　/　3.2</b><h1>После модернизации первого узла сеть ограничивает второй</h1>
<p>В сети циркулируют 8 заявок. Каждый прогон длится 3 000 000 с. В исходном У1 три прибора по 10 с. Ускорение до 6 с и расширение до пяти приборов дают одинаковую пропускную способность узла — 0,5 обслуживания/с.</p>
<p>Ускорение даёт наибольший прирост производительности сети (+31,49 %). При пяти приборах прирост составил 27,88 %, зато ожидание за цикл оказалось на 34,16 с короче, чем при ускорении. Само обслуживание при пяти приборах занимает примерно на 40 с больше за цикл, поскольку заявка в среднем посещает У1 десять раз.</p><main>"""
for j,title in [(1,'Производительность, циклов/с'),(2,'Средний цикл, с'),(3,'Ожидание за цикл, с'),(5,'Загрузка У2, %')]:
    top={1:.04,2:300,3:150,5:100}[j]
    html+='<section><strong>'+title+'</strong>'
    for name,c,r in zip(labels,colors,rows):
        html+=f'<article>{name}<span>{fmt(r[j],7 if j==1 else 2)}</span><i style="width:{100*r[j]/top}%;background:{c}"></i></article>'
    html+='</section>'
html+='</main>'
for title,head,inds in [('Проверка производительности','Модель|Циклы|GPSS, цикл/с|Теория, цикл/с',[0,1,10]),('Узлы сети','Модель|У1, %|У2, %|У3, %|Очередь У1|Очередь У2|Очередь У3',[4,5,6,7,8,9])]:
    html+=f'<h2>{title}</h2><div><table><tr>'+''.join('<th>'+h+'</th>' for h in head.split('|'))+'</tr>'
    for name,r in zip(labels,rows):
        html+='<tr><td>'+name+'</td>'+''.join('<td>'+fmt(r[j],0 if j==0 else 7 if j in (1,10) else 3)+'</td>' for j in inds)+'</tr>'
    html+='</table></div>'
html+='<p>Ожидание оценено по закону Литтла из средних длин очередей. Теоретическая производительность при восьми заявках рассчитана по модели Гордона — Ньюэлла. Новый предел сети равен 1/(5 × 5) = 0,04 цикла/с по У2.</p></html>'
(folder/'results.html').write_text(html,encoding='utf-8')
