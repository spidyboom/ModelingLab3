from make_31 import reference, pops, duration, out
import re

def parse(p):
    b=p.read_bytes()
    s=b[b.index(b'{\\rtf'):].decode('cp1251').replace('\\par\r\n','\n')
    def row(name):
        return next(t.split() for t in s.splitlines() if t.strip().startswith(name+' ') and len(t.split())>=3)
    m=int(float(row('POPSIZE')[2]))
    start,end=map(float,re.search(r'START TIME[^\n]*\n\s*([\d.]+)\s+([\d.]+)',s).groups())
    assert start==0 and end==duration
    cycles=int(row('DONECYCLES')[3])
    assert int(row('NEWCYCLE')[3])==cycles+m
    visits=[int(row('VISIT'+i)[3]) for i in 'ABC']
    assert sum(visits[1:])==int(row('OTHERNODE')[3])
    servers=[row('CENTER'+i) for i in 'ABC']
    queues=[row('LINE'+i) for i in 'ABC']
    assert sum(int(v[1])-int(v[2])+int(v[10]) for v in servers)==m
    assert [int(v[3]) for v in queues]==visits
    u=[float(v[8]) for v in servers]
    q=[float(v[5]) for v in queues]
    assert abs(sum(q)+sum(float(v[7]) for v in servers)-m)<.005
    x=cycles/end
    t=float(row('CYCLEDUR')[1])
    assert abs(t*x-m)<.01
    return m,cycles,x,t,u,q,visits
if __name__=='__main__':
    rows=sorted(parse(p) for p in out.glob('*.gpr'))
    assert [r[0] for r in rows]==pops
    prev=0
    for m,n,x,t,u,q,v in rows:
        print(m,n,round(x,7),round(100*(x/prev-1),3) if prev else '-',round(100*(x/reference(m)-1),3),t,u,q)
        prev=x
    def fmt(v,n=3):
        return f'{v:.{n}f}'.replace('.',',')
    def graph(title,curves,limit,digits):
        h=f'<section><b>{title}</b><svg viewBox="0 0 480 275">'
        X=lambda m:63+394*(m-1)/19
        Y=lambda v:221-192*v/limit
        for i in range(5):
            val=i*limit/4
            h+=f'<path d="M63 {Y(val)}h394" stroke="#d4dfe6"/><text x="55" y="{Y(val)+4}" text-anchor="end">{fmt(val,digits)}</text>'
        for m in [1,4,8,12,16,20]:
            h+=f'<text x="{X(m)}" y="241" text-anchor="middle">{m}</text>'
        h+=f'<path d="M{X(8)} 18v203" stroke="#a55522" stroke-dasharray="4 3"/><text x="{X(8)+6}" y="15">M* = 8</text><text x="260" y="265" text-anchor="middle">Заявок в сети</text>'
        for name,color,fn in curves:
            pts=' '.join(f'{X(r[0])},{Y(fn(r))}' for r in rows)
            h+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2"/>'
            for r in rows:
                h+=f'<circle cx="{X(r[0])}" cy="{Y(fn(r))}" r="3" fill="{color}"><title>{name} · M = {r[0]} · {fmt(fn(r),digits+2)}</title></circle>'
        return h+'</svg>'+'　'.join(f'<strong style="color:{c}">● {n}</strong>' for n,c,_ in curves)+'</section>'
    html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Замкнутая сеть · 2/5</title><style>body{font:16px/1.5 system-ui;margin:3% auto;padding:0 3%;max-width:1160px;color:#17364c}h1,h2{line-height:1.15}p{max-width:90ch}strong{color:#00776a}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:14px}section{background:#f3f7fa;padding:14px}svg{width:100%;font:13px system-ui;fill:#19354a}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums;text-align:right}td,th{padding:7px;border-bottom:1px solid #d7e4ea}th{background:#eef4f8}tr.hit,tr:hover{background:#d9f4e9}</style>
<strong>УИР 3　/　Часть 2　/　3.1　/　Вариант 2/5</strong><h1>Замкнутая сеть М1 достигает порога 2 % при восьми заявках</h1>
<p>При переходе от 7 к 8 заявкам производительность выросла на 1,852 %. Для порога 1 % первая подходящая точка — 10 заявок. В каждой точке сеть работала 3 000 000 с модельного времени.</p>
<p>За цикл заявка в среднем посещает узлы 10, 5 и 4 раза. Пределы по узлам равны 3/(10 × 10) = 0,030, 1/(5 × 5) = 0,040 и 1/(4 × 1,5) ≈ 0,167 цикла/с. Производительность ограничивает первый узел.</p><main>"""
    html+=graph('Производительность, циклов/с',[('Предел','#b45621',lambda r:.03),('GPSS','#12649a',lambda r:r[2])],.032,3)
    html+=graph('Загрузка приборов, %',[(f'У{i+1}',c,lambda r,i=i:r[4][i]*100) for i,c in enumerate(['#12649a','#00776a','#aa4d22'])],100,0)
    html+=graph('Среднее время за цикл, с',[('Пребывание','#12649a',lambda r:r[3]),('Ожидание','#00776a',lambda r:sum(r[5])/r[2])],700,0)
    html+=graph('Среднее число заявок в очереди',[(f'У{i+1}',c,lambda r,i=i:r[5][i]) for i,c in enumerate(['#12649a','#00776a','#aa4d22'])],16,0)
    html+='</main><h2>Результаты 14 прогонов</h2><div><table><tr>'+''.join('<th>'+v+'</th>' for v in 'M|Циклы|GPSS, цикл/с|Теория|Прирост, %|Цикл, с|Ожид., с|У1, %|У2, %|У3, %'.split('|'))+'</tr>'
    prev=None
    for m,n,x,t,u,q,v in rows:
        vals=[m,n,fmt(x,7),fmt(reference(m),7),fmt(100*(x/prev-1)) if prev else '—',fmt(t),fmt(sum(q)/x),*[fmt(z*100,1) for z in u]]
        html+=('<tr class="hit">' if m==8 else '<tr>')+''.join(f'<td>{z}</td>' for z in vals)+'</tr>'
        prev=x
    html+='</table></div><p>Прирост вычислен относительно предыдущего прогона. Последние два шага составляют по четыре заявки. Время ожидания оценено по закону Литтла как сумма средних длин очередей, делённая на производительность. Теоретические значения рассчитаны по модели Гордона — Ньюэлла.</p></html>'
    (out/'results.html').write_text(html,encoding='utf-8')
