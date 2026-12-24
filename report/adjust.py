from pathlib import Path
p=Path('render.py')
s=p.read_text().replace("def put(x,y,s,font=", "def put(x,y,s,font=")
s=s.replace("    c.setFillColor(color(col));c.setFont(font,sz)",'''    sub='₀₁₂₃₊ₙₖ'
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
    c.setFillColor(color(col));c.setFont(font,sz)''')
s=s.replace('    return s\ntex=',r'''    for ch,repl in zip('₀₁₂₃₊ₙₖ','0123+nk'):
        s=s.replace(ch, r'\textsubscript{'+repl+'}')
    return s.replace('≤',r'$\leq$').replace('≈',r'$\approx$').replace('√',r'$\surd$').replace('−',r'$-$')
tex=''')
s=s.replace('h=span*im.height/im.width','width=span*(.84 if file in ("upgrade","compare") else 1);h=width*im.height/im.width').replace("png',left,y-h+4,span,h","png',left+(span-width)/2,y-h+4,width,h")
s=s.replace('width=\\linewidth]{fig/',"width='+str(round(width/span,2))+r'\\linewidth]{fig/")
s=s.replace('\\setmonofont{DejaVu Sans Mono}',r'''\setmonofont{Latin Modern Mono}
\newfontfamily\cyrillicfont{Libertinus Serif}
\newfontfamily\cyrillicfontsf{Libertinus Sans}
\newfontfamily\cyrillicfonttt{Libertinus Mono}''')
p.write_text(s)
p=Path('content.py');s=p.read_text().replace("h('Новый предел')","").replace("h('Почему порядок результатов в двух сетях отличается')","").replace("p('При Эрланге замкнутый цикл занял 274,729 с. При таком же среднем входе в открытой сети получено 1 208,675 с для P и 666,275 с для D. При гиперэкспоненциальном обслуживании соответствующие времена равны 301,108, 531,010 и 412,643 с.')","").replace("p('В замкнутой сети изменение разброса обслуживания влияет на скорость возврата заявок. В разомкнутой сети интенсивность задаётся извне. Для H она ниже, чем для E, поэтому нагрузка У1 меньше. Меньшее время в HP по сравнению с EP нельзя приписать преимуществу гиперэкспоненциального закона. Эффект регулярности входа выделяется только внутри пар EP–ED и HP–HD.')","p('В обеих парах открытая сеть даёт более долгое пребывание, чем замкнутая. Для H интенсивность ниже, чем для E, поэтому сравнивать эффект регулярности входа следует внутри пар EP–ED и HP–HD.')")
p.write_text(s)
