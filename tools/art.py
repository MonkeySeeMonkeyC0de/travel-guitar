"""Generate face graphics and product illustration from the electrode centers."""
from layout import *
from pathlib import Path
ink='#111b26'; white='#f1f6ee'; acid='#d0fb69'; aqua='#68e5cd'; coral='#ff805d'
def rect(x,y,w,h,r,fill,edge='none',sw=.2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}" stroke-width="{sw}"/>'
def text(x,y,t,size,col=white,weight=600,anchor='middle',space=0):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans" fill="{col}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{space}">{t}</text>'
def circ(x,y,r,fill):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>'
def path(d,stroke,w):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round"/>'
def face(name):
    a=''
    for item in cells(name):
        x,y,w,h=(item[k] for k in ['x','y','width','height'])
        s=(y-18)//12
        if name=='fret':
            color=aqua if s<3 else acid
            a+=rect(x-w/2,y-h/2,w,h,2,'#263441','#546273')
            a+=rect(x-1.5,y-.4,3,.8,.4,color)
        elif item['side']:
            color=[acid,white,coral,white,white,white][s]
            a+=rect(x-w/2,y-h/2,w,h,2,'#253341',color,.24)
            a+=text(x,y+.96,item['function'],2.7,color)
        else:
            a+=rect(x-w/2,y-h/2,w,h,2,'#243442','#465567')
            a+=text(15,y+.97,rowNames[s],2.6)
            a+=rect(21,y-.65+s*.065,46,1.3-s*.13,.30,aqua if s<3 else acid)
    return a
def unit(n):
    r=rect(-3,3,162,102,6,'#060b0e')+rect(-3,-3,162,102,6,'#344251','#657585',.4)
    r+=rect(-.3,-.3,156.6,96.6,2,ink)
    for x,y in mounts:
        r+=circ(x,y,2.15,'#070e14')+circ(x,y,1.6,'#58636e')+circ(x,y,.79,ink)
    if n=='fret':
        for i in range(6):
            r+=text(18+24*i,8.6,f'{i+1} / {i+6} / {i+11}',2.24,white)
            r+=text(4.2,18+12*i+.7,rowNames[i],1.96)
        r+=text(35,90,'ROAM   /   06',3.1,white,700,'middle',.5)
        r+=text(117,90,'01     +     FRET',2.4,aqua)
    else:
        r+=text(35,8,'ROAM   /   06',3.1,white,700,'middle',.5)
        r+=text(117,90,'02     +     VOICE',2.4,acid)
        r+=text(40,90,'SWEEP     /     E   A   D   G   B   E',2.2)
        for i,x in enumerate(leds):
            r+=circ(x,7.5,2,'#050c13')+circ(x,7.5,1.5,[acid,'#424e38','#424e38',coral][i])
            r+=text(x,12.3,['01 / Em','06 / C','11 / G','LOOP'][i],1.78)
        r+=text(130,44,'R / 6',8,white,700)
        r+=text(130,51,'TOUCH INSTRUMENT',2.4,aqua)
        r+=text(130,68,'USB  +  PHONES',2.05)
    return r+face(n)
for n in centers:
    width=142 if n=='fret' else 97
    Path(f'hardware/pcb/{n}-skin.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="72mm" viewBox="7 12 {width} 72">'+face(n)+'</svg>')
a='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="922" viewBox="0 0 480 230.5">'
a+=rect(0,0,480,230.5,0,'#edf0eb')
a+=text(30,36,'ROAM',23,ink,700,'start',-.75)+text(109,36,'/ 06',23,'#15796d',700,'start',-.76)
a+=text(453,22,'TWO-PIECE TOUCH GUITAR',5.1,ink,700,'end',.65)
a+=text(453,33,'HARDWARE STUDY     /     REV A',3.8,'#3f625d',500,'end',.48)
a+=path('M 28 46 H 452','#a3b4b0',.42)
a+=path('M 196 74 C 196 50 265 50 265 74','#2f4144',2.8)
a+=rect(220,53.5,21,7,1.5,ink)+rect(226,53.3,3,7.4,.5,coral)
for x,n in [(38,'fret'),(244,'deck')]:
    a+=f'<g transform="translate({x} 73) scale(1.14)">'+unit(n)+'</g>'
a+=path('M 28 207 H 452','#a3b4b0',.42)+text(28,219,'36 FRETS   /   6 STRUM LANES   /   12 VOICES',4.3,ink,700,'start',.33)
a+=text(452,219,'E2    A2    D3    G3    B3    E4',4.3,'#15796d',700,'end',.45)
Path('media/roam.svg').write_text(a+'</svg>')
