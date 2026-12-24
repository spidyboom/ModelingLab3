from make_226 import out,plan,levels
import re
data={}
for k in (1,2,3):
    files=sorted(out.glob(f'K{k}.*.gpr'))
    for p,(mode,pct,a,b,u,loss,w) in zip(files,plan(k),strict=True):
        raw=p.read_bytes()
        lines=raw[raw.index(b'{\\rtf'):].decode('cp1251').replace(r'\par','').splitlines()
        def row(label):
            return next(line.split() for line in lines if line.strip().startswith(label+' ') and len(line.split())>2)
        vals={key:float(row(key)[2]) for key in ['MODEID','BASEPCT','GAPTIME','SVCTIME']}
        assert vals['MODEID']==(1 if mode=='A' else 2) and vals['BASEPCT']==pct
        assert abs(vals['GAPTIME']-a)<.00051 and abs(vals['SVCTIME']-b)<.00051
        pool=row('SRVPOOL'); line=row('LINEALL')
        arr,served,lost=[int(row(l)[3]) for l in ['ARRIVALS','SERVED','LOST']]
        assert int(pool[1])==k and int(line[1])<=59 and served+lost==50000
        assert arr-lost==int(line[3])==served+k-int(pool[2])+int(pool[10])
        assert int(pool[5])==served+k-int(pool[2])
        util=float(pool[8]);wait=float(row('WAITTIME')[1]);stay=float(row('STAYTIME')[1])
        data[mode,pct,k]=(a,b,u,util,wait,stay,arr,served,lost,p.name)
        if k==1:data['B',pct,k]=data[mode,pct,k]
        print(p.name,mode,pct,round(u,4),util,wait,stay,lost)
def fmt(x):
    return f'{x:.3f}'.replace('.',',') if isinstance(x,float) else str(x)
html="""<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>УИР 3 · Число приборов</title>
<style>body{font:16px/1.5 system-ui;color:#17364c;margin:3% auto;padding:0 3%;max-width:1150px}h1,h2{line-height:1.2}p{max-width:92ch}strong{color:#04746a}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,430px),1fr));gap:14px}section{padding:14px;background:#f2f7fa}svg{width:100%;font:13px system-ui;fill:#17364c}div{overflow:auto}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums;white-space:nowrap;text-align:right}td,th{padding:6px;border-bottom:1px solid #d9e5eb}th,tr:nth-child(3n+2){background:#eff5f7}tr:hover{background:#d7f3e9}small{color:#4f6577}h2{margin-top:36px}section,tr{break-inside:avoid}</style>
<strong>УИР 3　/　Часть 1　/　2.2.6</strong><h1>Как число приборов влияет на ожидание и время в системе</h1>
<p>Одна общая очередь на 59 мест. Интервалы между заявками и длительность обслуживания распределены экспоненциально. В каждом из 20 прогонов зарегистрировано 50 000 выходов. Четыре прогона с одним прибором использованы в обеих сериях.</p>"""
colors=['#1b629c','#008073','#b64c14']
for mode in 'AB':
    if mode=='A':
        html+='<h2>А. Неизменный поток и время обслуживания</h2><p>Процент в строке — целевая загрузка одного прибора до расширения системы. При добавлении приборов средняя занятость каждого падает. При исходных 99 % среднее ожидание сократилось с 5 792,785 до 7,755 с. С двумя и тремя приборами в этой серии потерь не было.</p>'
    else:
        html+='<h2>Б. Одинаковая целевая загрузка</h2><p>Для K приборов средний интервал равен 169,7624 / √K с. Среднее обслуживание подобрано для каждой загрузки с учётом ограничения очереди. При 50 % переход от двух приборов к трём сократил ожидание на 15,946 с, но увеличил время в системе на 10,977 с. Обслуживание стало дольше.</p>'
    html+='　'.join(f'<b style="color:{c}">● {i} {"прибор" if i==1 else "прибора"}</b>' for i,c in enumerate(colors,1))+'<main>'
    for col,label in [(4,'Среднее ожидание, с'),(5,'Среднее время в системе, с')]:
        html+=f'<section><b>{label}</b><svg viewBox="0 0 470 320">'
        for j,pct in enumerate(levels):
            values=[data[mode,pct,k][col] for k in (1,2,3)]
            y=12+j*78
            html+=f'<text x="0" y="{y+34}">{pct} %</text>'
            for h,v in enumerate(values):
                width=310*v/max(values)
                html+=f'<rect x="48" y="{y+20*h}" width="{width}" height="14" fill="{colors[h]}"/><text x="{55+width}" y="{y+20*h+12}">{fmt(v)}</text>'
        html+='</svg><small>У каждой группы свой масштаб. Сравнивай полосы внутри одной строки загрузки.</small></section>'
    html+='</main><div><table><tr>'+''.join('<th>'+s+'</th>' for s in 'Цель|Приборы|Интервал, с|Обслуж., с|Загр. расч.|Загр. GPSS|Ожид., с|В системе, с|Вход|Обслужено|Потери'.split('|'))+'</tr>'
    for pct in levels:
        for k in (1,2,3):
            *vals,name=data[mode,pct,k]
            html+=f'<tr title="{name}"><td>{pct} %</td><td>{k}</td>'+''.join('<td>'+fmt(v)+'</td>' for v in vals)+'</tr>'
    html+='</table></div>'
html+='<p>Интервал и обслуживание — заданные средние значения. Загрузка GPSS взята из UTIL для SRVPOOL. Ожидание измерено по WAITTIME, пребывание — по STAYTIME. Число поступивших включает заявки, оставшиеся в системе к моменту остановки.</p></html>'
assert html.count('<rect ')==48 and html.count('<tr title=')==24
(out/'results.html').write_text(html,encoding='utf-8')
