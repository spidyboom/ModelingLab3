from check_31 import parse,out,duration
import re
folder=out.parent/'33'
m,n,x,t,u,q,_=parse(next(out.glob('Closed25.*.8.gpr')))
rates=[x,.024,.0255,.027,.0285]
def read_open(p):
    b=p.read_bytes()
    s=b[b.index(b'{\\rtf'):].decode('cp1251').replace('\\par\r\n','\n')
    def row(name):
        return next(l.split() for l in s.splitlines() if l.strip().startswith(name+' ') and len(l.split())>=3)
    start,end=map(float,re.search(r'START TIME[^\n]*\n\s*([\d.]+)\s+([\d.]+)',s).groups())
    assert start==0 and end==duration
    j=int(float(row('RUNNUM')[2]))
    rate=rates[j-1]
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
if __name__=='__main__':
    data=sorted(read_open(p) for p in folder.glob('*.gpr'))
    assert [r[0] for r in data]==[1,2,3,4,5]
    for r in data: print(r)
    html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>3.3 · Разомкнутая сеть</title>
<style>body{font:16px/1.5 system-ui;color:#17364c;margin:3% auto;padding:0 3%;max-width:1130px}h1,h2{line-height:1.15}p{max-width:92ch}b{color:#00776a}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:14px}section{background:#f2f7fa;padding:14px}svg{width:100%;font:13px system-ui;fill:#19354a}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;text-align:right}td,th{padding:7px;border-bottom:1px solid #d7e4ea}th{background:#edf4f8}tr:hover{background:#d9f4e9}</style>
<b>УИР 3　/　Вариант 2/5　/　3.3</b><h1>При одинаковой загрузке У1 заявка проводит в разомкнутой сети втрое больше времени</h1>
<p>При M = 8 замкнутая сеть завершает 85 942 цикла за 3 000 000 с. Эту производительность задали как интенсивность входа в первом опыте. За то же время поступило 85 967 заявок, вышло 85 952, в сети осталось 15. В обеих сетях У1 занят на 95,7 %. В замкнутой сети число заявок ограничено, а в разомкнутой случайные всплески поступлений увеличивают очередь.</p>
<h2>Сравнение при заданном входе 0,0286473 заявки/с</h2>"""
    def table(head,rows):
        return '<div><table><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</table></div>'
    first=data[0]
    html+=table('Сеть|Заявок в среднем|Очередь У1|Ожидание, с|Цикл или пребывание, с|Выход за 1 с',[
      ['Замкнутая',m,fmt(q[0]),fmt(sum(q)/x),fmt(t),fmt(x,7)],
      ['Разомкнутая',fmt(first[6]),fmt(first[8][0]),fmt(first[5]),fmt(first[4]),fmt(first[3],7)]])
    html+='<h2>Что происходит при росте потока</h2><p>По горизонтали — целевая загрузка У1 в процентах. На графиках показаны опыты 2–5. Сравнительный опыт 1 приведён отдельно в таблицах.</p><main>'
    for title,curves,top in [('Время в сети, с',[('Пребывание',lambda r:r[4]),('Ожидание',lambda r:r[5])],800),('Средняя длина очереди',[(f'У{i+1}',lambda r,i=i:r[8][i]) for i in range(3)],20)]:
        html+=f'<section><strong>{title}</strong><svg viewBox="0 0 450 248">'
        for j in range(5):
            html+=f'<path d="M44 {212-45*j}h375" stroke="#d2dfe8"/><text x="37" y="{216-45*j}" text-anchor="end">{top*j//4}</text>'
        for j in range(4):html+=f'<text x="{44+125*j}" y="236" text-anchor="middle">{80+j*5}%</text>'
        for h,((label,fn),color) in enumerate(zip(curves,['#12649a','#00776a','#b65122'])):
            html+=f'<text x="{45+h*135}" y="16" fill="{color}">● {label}</text>'
            pts=' '.join(f'{44+125*j},{212-180*fn(r)/top}' for j,r in enumerate(data[1:]))
            html+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"/>'
            for j,r in enumerate(data[1:]):html+=f'<circle cx="{44+125*j}" cy="{212-180*fn(r)/top}" r="4" fill="{color}"><title>{label} · {fmt(fn(r))}</title></circle>'
        html+='</svg></section>'
    html+='</main><h2>Пять прогонов GPSS</h2>'
    html+=table('№|Задано, 1/с|Вход, 1/с|Выход, 1/с|Пребывание, с|Ожидание, с|Заявок в сети|У1, %|У2, %|У3, %',[[r[0],*[fmt(v,7) for v in r[1:4]],*[fmt(v) for v in r[4:7]],*[fmt(v*100,1) for v in r[7]]] for r in data])
    html+='<p>Ожидание оценено по закону Литтла через сумму средних длин очередей и фактическую интенсивность выхода. Среднее пребывание взято из CYCLEDUR. Пределы по узлам равны 0,03, 0,04 и 0,1667 заявки/с. Для стационарной работы нужно λ &lt; 0,03 заявки/с. При росте загрузки У1 с 80 до 95 % его очередь выросла с 2,744 до 16,651 заявки.</p></html>'
    (folder/'results.html').write_text(html,encoding='utf-8')
