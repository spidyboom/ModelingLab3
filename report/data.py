import sys,os,re,math,json
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
os.chdir(Path(__file__).parent)
root=Path('..').resolve()
sys.path[:0]=[str(root),str(root/'part2')]
from read_reports import read_report
from check_31 import parse,reference,pops
from check_33 import read_open
from make_31 import model
def load(path,end,key):
    p=root/(path+'.py')
    ns={'__file__':str(p),'__name__':'dataonly','print':lambda *x:None}
    exec(p.read_text().split(end)[0],ns)
    return ns[key]
D=load('check_222','def f(v','data')
F=load('check_223','def metric','data')
S=load('check_224','def metric','data')
Q=load('check_225','def f(','series')
K=load('check_226','def fmt','data')
C=load('part2/check_34',"if __name__",'series')
O=load('part2/check_35','def f(','rows')
N=sorted(read_open(p) for p in (root/'part2/33').glob('*.gpr'))
B=sorted(read_report(p) for p in root.glob('UIR3_System1*.gpr'))
R=[parse(next((root/'part2'/d).glob(p))) for d,p in [('31','Closed25.*.8.gpr'),('32','Fast*.gpr'),('32','More*.gpr')]]
L=[50,75,95,99]
colors=['#126c68','#274e8b','#b64c1b','#785593','#9b7611']
mpl.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#7a8d98','text.color':'#172f42','axes.labelcolor':'#172f42','axes.titleweight':'bold','axes.titlelocation':'left','xtick.color':'#294052','ytick.color':'#294052','axes.formatter.useoffset':False})
def save(name):
    plt.savefig('fig/'+name+'.png',dpi=230,bbox_inches='tight',pad_inches=.06)
    plt.close()
def pair(name,labels,panels):
    fig,axes=plt.subplots(1,2,figsize=(8.1,2.72),layout='constrained')
    for ax,(title,xlabel,seq) in zip(axes,panels):
        for i,(x,y) in enumerate(seq):
            ax.plot(x,y,lw=1.65,marker='os^Dx'[i],markersize=3.7,color=colors[i],label=labels[i])
        ax.set_title(title,fontsize=10);ax.set_xlabel(xlabel);ax.grid(axis='y',alpha=.25)
        if name in ['base','trans','buf']: ax.set_xscale('log')
        if name=='buf':ax.set_xticks([1,4,16,64,256,1000],['1','4','16','64','256','1000'])
        if name in ['inputs','svc','open','kcount']:ax.set_xticks(x)
        if name in ['crit','closed','vary']:ax.set_xticks([1,4,8,12,16,20])
        if name in ['crit','closed']:ax.axvline(8,color='#687786',ls=':',lw=1)
        ax.legend(fontsize=7.7,loc='best',framealpha=.9,borderpad=.3)
        if name not in ('base','trans'):ax.set_ylim(bottom=0)
    save(name)
def diagram(name):
    fig,ax=plt.subplots(figsize=(8.2,2.36));ax.set(xlim=(0,10),ylim=(0,3));ax.axis('off')
    def box(x,y,w,s):
        ax.add_patch(FancyBboxPatch((x,y),w,.76,boxstyle='round,pad=.03,rounding_size=.09',fc='#eef5f6',ec=colors[0],lw=1.25))
        ax.text(x+w/2,y+.38,s,ha='center',va='center',fontsize=10)
    def arrow(a,b,s='',pos=None,rad=0):
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,color='#334f68',lw=1.3,connectionstyle=f'arc3,rad={rad}'))
        if s:ax.text(*pos,s,ha='center',va='center',fontsize=9.5)
    if name=='smo':
        box(.1,1.08,1.7,'Входной поток')
        for i,y in enumerate([2,.16]):
            box(3.2,y,2.2,['Очередь: 1 место','Очередь: 4 места'][i])
            box(6.25,y,1.9,f'П{i+1}   ·   10 с')
            arrow((1.84,1.46),(3.15,y+.38),['0,7','0,3'][i],(2.38,2.22 if not i else .70))
            arrow((5.43,y+.38),(6.21,y+.38));arrow((8.18,y+.38),(9.76,y+.38),'Выход',(9,y+.7))
        ax.text(4.3,1.45,'При заполнении очереди — отказ',fontsize=9,ha='center',color=colors[2])
    else:
        box(2.75,1.1,2.35,'У1   ·   3 прибора\n10 с')
        for y,n,t in [(2.08,2,'5'),(.1,3,'1,5')]:
            box(7.35,y,2.35,f'У{n}   ·   1 прибор\n{t} с')
            dy=1 if n==2 else -1
            arrow((5.13,1.48+dy*.29),(7.31,y+.38+dy*.21),'0,5' if n==2 else '0,4',(6.08,1.48+dy*1.11))
            arrow((7.31,y+.38-dy*.24),(5.13,1.48-dy*.01),'1',(6.3,1.48+dy*.12))
        if name=='closednet':
            arrow((2.72,1.7),(2.72,1.22),'0,1',(1.39,2.29),4.3)
            ax.text(1.24,.53,'Новый цикл',ha='center')
        else:
            arrow((.1,1.75),(2.72,1.75),'Вход λ',(1.4,2.11))
            arrow((2.72,1.2),(.1,1.2),'Выход 0,1',(1.4,.83))
    save(name)
for name in ['smo','closednet','opennet']:diagram(name)
def panel(title,xlab,x,ys):return (title,xlab,[(x,y) for y in ys])
x=[r[0] for r in B]
pair('base',['GPSS','Расчёт'],[panel(t,'Число выходов N',x,[[float(r[i]) for r in B],[val]*9]) for t,i,val in [('Доля потерь',7,.6216),('Ожидание, с',11,17.741)]])
pair('trans',[f'{j} %' for j in [10,30,50,70,90]],[panel(t,'Число выходов N',x,[[float(r[i]) for r in D['A'+str(j)][0]] for j in [10,30,50,70,90]]) for t,i in [('Фактическая загрузка',10),('Вероятность потери',7)]])
for name,db,keys,lab in [('inputs',F,'TEP',['Трасса','Эрланг-2','Простейший']),('svc',S,'EPH',['Эрланг-2','Экспоненц.','Гиперэксп.'])]:
    pair(name,lab,[panel(title,'Целевая загрузка, %',L,[[float(db[k+str(j)][0][idx])*scale for j in L] for k in keys]) for title,idx,scale in [('Потери, %',7,100),('Среднее ожидание, с',11,1)]])
pair('buf',['50 %','90 %'],[(t,'Мест в каждой очереди', [([r[0] for r in Q[j][1]],[r[i] for r in Q[j][1]]) for j in [50,90]]) for t,i in [('Потери, %',2),('Среднее ожидание, с',4)]])
pair('kcount',['1 прибор','2 прибора','3 прибора'],[panel(t,'Базовая загрузка, %',L,[[K[key,j,k][4] for j in L] for k in [1,2,3]]) for key,t in [('A','А. Ожидание при том же потоке, с'),('B','Б. При одинаковой загрузке, с')]])
pair('crit',['GPSS','Расчёт'],[panel(t,'Заявок в сети M',pops,[[C[1][j][i] for j in pops],[reference(j) if not i else j/reference(j) for j in pops]]) for i,t in [(0,'Производительность, цикл/с'),(1,'Продолжительность цикла, с')]])
for name,rs,xs in [('closed',[parse(p) for p in sorted((root/'part2/31').glob('*.gpr'),key=lambda p:int(p.name.split('.')[-2]))],pops),('open',N[1:],[80,85,90,95])]:
    pair(name,['У1','У2','У3'],[panel(t,'Заявок M' if name=='closed' else 'Заданная загрузка У1, %',xs,[[r[idx][i]*scale for r in rs] for i in range(3)]) for t,idx,scale in [('Загрузка, %',4 if name=='closed' else 7,100),('Средняя очередь, заявок',5 if name=='closed' else 8,1)]])
pair('vary',['Эрланг-2','Экспоненц.','Гиперэксп.'],[panel(t,'Число заявок M',pops,[[db[j][i] for j in pops] for db in C]) for i,t in [(0,'Производительность, цикл/с'),(4,'Очередь в У2, заявок')]])
def hist(p,field):
    s=p.read_bytes().decode('cp1251').replace(r'\par','')
    m=re.search('^ '+field+r' +([\d.]+) +([\d.]+) +0 *$',s.replace('\r',''),re.M)
    vals=[]
    for l in s.replace('\r','')[m.end():].strip().splitlines():
        if ' - ' not in l:break
        vals.append(int(l.split()[-2]))
    assert vals
    return np.array(vals)*100/sum(vals),float(m[2])/float(m[1])
def report(p):return next(root.glob(p))
def hfig(name,panels):
    fig,axs=plt.subplots(1,2,figsize=(8.1,2.66),layout='constrained')
    for ax,(title,vals,step) in zip(axs,panels):
        h=np.array(vals);X=np.arange(len(h))
        ax.bar(X,h,color=colors[0],width=.91);ax.set_title(title,fontsize=10)
        ax.set_ylabel('Доля, %');ax.set_xlabel('Верхняя граница интервала, с')
        ix=list(range(0,len(h)-2,max(1,len(h)//5)))+[len(h)-1]
        ax.set_xticks(ix,[str((i+1)*step) for i in ix[:-1]]+['>'+str((len(h)-1)*step)],fontsize=8)
    save(name)
base=report('UIR3_System1_10000*.gpr')
wh=hist(base,'WAITTIME')[0]
print('wait0',wh[0])
hfig('smohist',[('Ожидание, положительные интервалы',np.pad(wh[1:],(0,30-len(wh))),5),('Пребывание в СМО',hist(base,'STAYTIME')[0],5)])
cf=['part2/31/Closed25.*.8.gpr','part2/33/Open25.*.1.gpr']
hfig('nethist',[(t,hist(report(p),'CYCLEDUR')[0],50) for t,p in zip(['Замкнутая сеть, M = 8','Разомкнутая сеть, тот же вход'],cf)])
Z=[np.load('extra'+k+'.npz') for k in 'CO']
hfig('supp',[('У1. Ожидание с учётом нулей',Z[1]['hist0'],10),('У1. Пребывание',Z[1]['hist1'],10)])
print('data ready')
import pickle
with open('stats.bin','wb') as fh:pickle.dump(({k:([tuple(r) for r in v[0]],*v[1:]) for k,v in D.items()},F,S,Q,K,C,O,N,B,R,L,pops,[dict(v) for v in Z]),fh)
