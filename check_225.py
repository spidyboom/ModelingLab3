from pathlib import Path
import re
from math import log2
from read_reports import read_report
d=Path(__file__).resolve().parent/'225'
series={}
for load,caps in [(50,[1,2,4,8,12,16,24,1000]),(90,[1,2,4,8,16,32,64,128,1000])]:
    rows=[]
    files=sorted(d.glob(f'Q{load}.*.gpr'),key=lambda p:int(p.name.split('.')[-2]))
    assert len(files)==len(caps)+2
    for i,p in enumerate(files):
        r=read_report(p)
        n,start,end,a,s,l,left,loss,ua,ub,u,w,sd,t,st,file=r
        raw=p.read_bytes().decode('cp1251')
        v={k:float(x) for k,x in re.findall(r'^ (CAPBUF|REPLAY|MEANA|MEANB|PEAKBUF) +0 +([\d.]+)',raw,re.M)}
        c=int(v['CAPBUF'])
        q=re.findall(r'^ LINE[AB] +(\d+) +(\d+) +(\d+) ',raw,re.M)
        assert len(q)==2 and all(int(x[0])<=c for x in q)
        assert n==50000 and float(start)==0 and abs(u-load/100)<.005
        assert sum(int(x[2]) for x in q)==a-l
        assert sum(int(x[1]) for x in q)<=left<=sum(int(x[1]) for x in q)+2
        if i<len(caps):
            assert c==caps[i] and v['REPLAY']==0
            if c==1000:
                peak=max(int(x[0]) for x in q)
                assert peak==v['PEAKBUF'] and l==0
                ref=r[:-1]; means=v['MEANA'],v['MEANB']
        else:
            assert v['REPLAY']==i-len(caps)+1 and means==(v['MEANA'],v['MEANB'])
            if i==len(caps):assert c==peak and r[:-1]==ref
            else:assert c==peak-1 and l>0
        rows.append((c,l,100*l/a,u,float(w),float(t),a,s,left,v['MEANA'],v['MEANB'],int(q[0][0]),int(q[1][0]),file))
    series[load]=(peak,sorted(rows))
    print(load,peak,rows[-2],rows[-1])
def f(x):
    return (f'{x:.4f}' if x<1 else f'{x:.3f}').replace('.',',') if isinstance(x,float) else str(x)
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2.2.5 · Ёмкость очередей</title>
<style>body{margin:3% auto;padding:0 3%;max-width:1150px;font:16px/1.5 system-ui;color:#17364c}h1,h2{line-height:1.15}b{color:#006f65}p{max-width:92ch}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,335px),1fr));gap:12px}section{background:#f2f7fa;padding:12px}svg{width:100%;font:12px system-ui;fill:#23425a}div{overflow:auto}table{border-collapse:collapse;width:100%;text-align:right;font-size:14px;font-variant-numeric:tabular-nums;white-space:nowrap}td,th{padding:6px;border-bottom:1px solid #d7e4ea}th{background:#edf4f8}tr.hit{background:#d7f3e9}tr:hover{background:#fff1d6}small{color:#4b6377}h2{margin-top:36px}</style>
<b>УИР 3　/　2.2.5</b><h1>Сколько мест нужно в каждой очереди</h1>
<p>При целевой загрузке 50 % хватило 14 мест, при 90 % — 59. В каждом контрольном прогоне с одним местом меньше потерялась одна заявка. Вывод относится к этим последовательностям случайных чисел и 50 000 выходов на прогон.</p>
<p>Заявки распределялись в пропорции 70/30. В основной серии при изменении ёмкости среднее время обслуживания каждого прибора подбирали заново для сохранения загрузки. В трёх контрольных прогонах для каждой загрузки времена обслуживания и начальные значения генераторов совпадали.</p>"""
for load,(peak,rows) in series.items():
    html+=f'<h2>Загрузка {load} % · минимум {peak} мест в каждой очереди</h2><main>'
    for col,label in [(2,'Потери среди поступивших, %'),(4,'Среднее ожидание, с'),(5,'Среднее пребывание, с')]:
        top=max(r[col] for r in rows)*1.05
        def X(c):return 54+266*log2(c)/log2(1000)
        def Y(y):return 162-140*y/top
        html+=f'<section><b>{label}</b><svg viewBox="0 0 345 199">'
        for i in range(5):
            y=Y(top*i/4)
            html+=f'<path d="M54 {y}h266" stroke="#d1dfe6"/><text x="48" y="{y+4}" text-anchor="end">{top*i/4:.0f}</text>'
        for c in [1,4,16,64,256,1000]:
            html+=f'<text x="{X(c)}" y="183" text-anchor="middle">{c}</text>'
        pts=' '.join(f'{X(r[0])},{Y(r[col])}' for r in rows)
        html+=f'<path d="M{X(peak)} 14v148" stroke="#c45419" stroke-dasharray="4 3"/><polyline points="{pts}" stroke="#08766e" stroke-width="2" fill="none"/>'
        for r in rows:
            html+=f'<circle cx="{X(r[0])}" cy="{Y(r[col])}" r="3.3" fill="#08766e"><title>{r[0]} мест · {f(r[col])}</title></circle>'
        html+='</svg></section>'
    html+='</main><small>По горизонтали — мест на очередь, логарифмическая шкала. Пунктир отмечает проверенный минимум. В таблице b₁ и b₂ — среднее обслуживание в секундах, max₁ и max₂ — максимумы очередей.</small><div><table><tr>'
    html+=''.join('<th>'+k+'</th>' for k in 'Мест|Потери|% потерь|Загрузка|Ожид., с|В системе, с|Вход|Обслужено|Осталось|b₁|b₂|max₁|max₂'.split('|'))+'</tr>'
    for r in rows:
        html+=f'<tr title="{r[-1]}" class="{"hit" if r[0]==peak else ""}">'+''.join('<td>'+f(v)+'</td>' for v in r[:-1])+'</tr>'
    html+='</table></div>'
html+='<h2>Как проверяли минимум</h2><p>В прогоне с запасом в 1 000 мест измерили максимальную длину каждой очереди. Затем обеим очередям задали больший из двух максимумов. Счётчики заявок, времена и загрузки совпали с контрольным прогоном. При уменьшении ёмкости на одно место впервые возник отказ. Нулевые наблюдаемые потери не гарантируют нулевую вероятность отказа в будущем.</p></html>'
(d/'results.html').write_text(html,encoding='utf-8')
