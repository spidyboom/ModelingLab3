from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import simpleSplit
from PIL import Image
from pathlib import Path
import json,re
for alias,font in [('T','Times New Roman'),('B','Times New Roman Bold'),('A','Arial'),('AB','Arial Bold'),('M','Courier New')]:
    pm.registerFont(TTFont(alias,'/System/Library/Fonts/Supplemental/'+font+'.ttf'))
W,H=A4;left=64;right=W-46;span=right-left
c=Canvas('../output/pdf/UIR3_2-5.pdf',pagesize=A4)
c.setTitle('Исследование СМО и СеМО. УИР 3. Вариант 2/5')
c.setAuthor('Мыц И. Е., Рябов Г. А.')
navy='#182f43';green='#14635f';ink='#162331';grey='#41596b'
def put(x,y,s,font='T',sz=12,col=ink,align='left'):
    sub='₀₁₂₃₊ₙₖ'
    if any(z in s for z in sub):
        segments=[(ch,sz*.7 if ch in sub else sz, -sz*.2 if ch in sub else 0) for ch in s]
        segments=[('0123+nk'[sub.index(ch)] if ch in sub else ch,size,offset) for ch,size,offset in segments]
        total=sum(pm.stringWidth(ch,font,size) for ch,size,_ in segments)
        if align=='center':x-=total/2
        if align=='right':x-=total
        for ch,size,offset in segments:
            put(x,y+offset,ch,font,size,col)
            x+=pm.stringWidth(ch,font,size)
        return
    c.setFillColor(color(col));c.setFont(font,sz)
    getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x,y,s)
def line(y):
    c.setStrokeColor(color('#afc3ca'));c.setLineWidth(.6);c.line(left,y,right,y)
def esc(s):
    s=re.sub(r'([%&#_$])',r'\\\1',str(s))
    for ch,repl in zip('₀₁₂₃₊ₙₖ','0123+nk'):
        s=s.replace(ch, r'\textsubscript{'+repl+'}')
    return s.replace('≤',r'$\leq$').replace('≈',r'$\approx$').replace('√',r'$\surd$').replace('−',r'$-$')
tex=[r'''% Compile with XeLaTeX, twice. TeX Live with Russian language support.
\documentclass[12pt,a4paper]{article}
\usepackage[margin=20mm, left=23mm, right=16mm]{geometry}
\usepackage{fontspec,polyglossia,amsmath,graphicx,booktabs,xcolor,fancyvrb,hyperref}
\setdefaultlanguage{russian}
\setmainfont{Libertinus Serif}
\setsansfont{Libertinus Sans}
\setmonofont{Latin Modern Mono}
\newfontfamily\cyrillicfont{Libertinus Serif}
\newfontfamily\cyrillicfontsf{Libertinus Sans}
\newfontfamily\cyrillicfonttt{Libertinus Mono}
\definecolor{accent}{HTML}{14635F}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\renewcommand{\arraystretch}{1.13}
\newcommand{\fit}[1]{\begingroup\sbox0{#1}\ifdim\wd0>\linewidth\resizebox{\linewidth}{!}{\usebox0}\else\usebox0\fi\endgroup}
\begin{document}
\thispagestyle{empty}''']
def out(s):tex.append(s)
pages=json.loads(Path('report.json').read_text())
for idx,page in enumerate(pages,1):
    group,title,items=page
    c.bookmarkPage('p'+str(idx));c.addOutlineEntry(title,'p'+str(idx))
    if idx==1:
        for y,text,sz,bold,align in items:
            put(right if align=='right' else W/2,y,text,'B' if bold else 'T',sz,ink,align)
            out('{'+chr(92)+('raggedleft' if align=='right' else 'centering')+r'\fontsize{'+str(sz)+'}{'+str(sz+3)+r'}\selectfont '+(r'\bfseries ' if bold else '')+esc(text)+r'\par}')
            if y in (698,435,197):out(r'\vfill')
        c.showPage();continue
    put(left,H-38,'ИТМО    /    МОДЕЛИРОВАНИЕ    /    УИР 3','AB',8.3,grey)
    put(right,H-38,group,'A',8.6,grey,'right');line(H-47)
    put(left,31,'P3310     •     И. Е. Мыц, Г. А. Рябов','A',8.4,grey);put(right,31,str(idx),'AB',9,navy,'right')
    y=H-78
    for s in simpleSplit(title,'B',19,span):put(left,y,s,'B',19,navy);y-=22
    y-=2
    out(r'\clearpage{\small\sffamily\color{accent}'+esc(group)+r'\par}\section*{'+esc(title)+'}')
    for kind,part in items:
        if kind in ('p','h','note','eq'):
            font,sz,lead,col={'p':('T',12.1,15.5,ink),'h':('AB',11.4,15,green),'note':('A',9.2,12.1,grey),'eq':('B',12.3,16,navy)}[kind]
            if kind=='h':y-=4
            text=part if kind!='eq' else part[0]
            for s in simpleSplit(text,font,sz,span):
                put((left+right)/2 if kind=='eq' else left,y,s,font,sz,col,'center' if kind=='eq' else 'left')
                y-=lead
            y-=6
            if kind=='eq':out(r'\['+part[1]+r'\]')
            elif kind=='h':out(r'{\sffamily\bfseries\color{accent}'+esc(text)+r'\par}')
            elif kind=='note':out(r'{\small '+esc(text)+r'\par}')
            else:out(esc(text)+r'\par')
        elif kind=='table':
            rows=part;nc=len(rows[0]);assert all(len(r)==nc for r in rows)
            size=10.3
            while True:
                widths=[max(pm.stringWidth(r[i],'AB' if j==0 else 'A',size) for j,r in enumerate(rows))+9 for i in range(nc)]
                if sum(widths)<span:break
                size-=.15
            assert size>7.3,(title,rows[0],size)
            widths=[w+(span-sum(widths))/nc for w in widths]
            y+=6
            height=18 if len(rows)<=12 else 16.4
            for j,r in enumerate(rows):
                if j==0 or j%2==0:
                    c.setFillColor(color('#e3efef' if not j else '#f3f6f8'));c.rect(left,y-height,span,height,fill=1,stroke=0)
                x=left
                for i,s in enumerate(r):
                    put(x+5 if not i else x+widths[i]-5,y-height/2-size*.34,s,'AB' if not j else 'A',size,navy if not j else ink,'left' if not i else 'right')
                    x+=widths[i]
                y-=height
            line(y);y-=19
            out(r'{\centering\small\fit{\begin{tabular}{l'+'r'*(nc-1)+r'}\toprule')
            for j,r in enumerate(rows):out(' & '.join(map(esc,r))+r' \\'+(r'\midrule' if not j else ''))
            out(r'\bottomrule\end{tabular}}\par}')
        elif kind=='fig':
            file,caption=part
            im=Image.open('fig/'+file+'.png');width=span*(.84 if file in ("upgrade","compare") else 1);h=width*im.height/im.width
            c.drawImage('fig/'+file+'.png',left+(span-width)/2,y-h+4,width,h,mask='auto');y-=h+8
            for s in simpleSplit(caption,'A',9.1,span):put(left,y,s,'A',9.1,grey);y-=12
            y-=10
            out(r'{\centering\includegraphics[width='+str(round(width/span,2))+r'\linewidth]{fig/'+file+r'.png}\par}{\small '+esc(caption)+r'\par}')
        elif kind=='code':
            s=Path('code/'+part).read_text().rstrip().splitlines()
            sz=min(9.7,span/(max(map(len,s))*.601))
            for l in s:put(left,y,l,'M',sz,ink);y-=sz*1.21
            y-=8
            out(r'\VerbatimInput[fontsize=\footnotesize]{code/'+part+'}')
    print(idx,round(y),title)
    c.showPage()
c.save()
out(r'\end{document}')
Path('UIR3.tex').write_text('\n'.join(tex))
