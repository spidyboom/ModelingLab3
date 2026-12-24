from content import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
def bars(name,labels,series):
    fig,ax=plt.subplots(1,2,figsize=(8.1,2.51),layout='constrained')
    for panel,(title,groups) in zip(ax,series):
        x=np.arange(len(labels));w=.74/len(groups)
        for j,(label,values) in enumerate(groups):
            panel.bar(x+(j-(len(groups)-1)/2)*w,values,w*.95,label=label,color=['#126c68','#274e8b','#b64c1b'][j])
        panel.set_xticks(x,labels,fontsize=8.4);panel.set_title(title,fontsize=10,loc='left',weight='bold')
        panel.set_ylim(0,max(max(v) for _,v in groups)*1.36);panel.tick_params(axis='y',labelsize=8)
        panel.spines[['top','right']].set_visible(False);panel.grid(axis='y',alpha=.2)
        panel.legend(loc='upper center',ncols=len(groups),fontsize=7.6,frameon=False,handlelength=1.2,columnspacing=1.1)
    fig.savefig('fig/'+name+'.png',dpi=230,pad_inches=.06,bbox_inches='tight')
bars('upgrade',['База','Ускорение','5 приборов'],[('Время за цикл, с',[('Ожидание',[sum(r[5])/r[2] for r in R]),('Весь цикл',[r[3] for r in R])]),('Загрузка приборов, %',[(f'У{i+1}',[100*r[4][i] for r in R]) for i in range(3)])])
bars('compare',['Эрланг-2','Гиперэксп.'],[(t,[('Замкнутая',[C[i][8][j+1] for i in (0,2)]),('Вход P',[O[k+'P'][j] for k in 'EH']),('Вход D',[O[k+'D'][j] for k in 'EH'])]) for j,t in enumerate(['Цикл или пребывание, с','Ожидание, с'])])
