"""Run from repo root using KiCad 9's pcbnew Python interpreter."""
import csv
import pcbnew as k
from layout import *
from pathlib import Path
mm=k.FromMM
def pos(x,y): return k.VECTOR2I(mm(x),mm(y))
def layers(*ids):
    z=k.LSET()
    for n in ids: z.AddLayer(n)
    return z
def fp(ref):
    f=k.FOOTPRINT(board)
    f.SetReference(ref);f.SetValue(ref)
    f.Reference().SetVisible(False);f.Value().SetVisible(False)
    f.SetAttributes(k.FP_BOARD_ONLY | k.FP_EXCLUDE_FROM_POS_FILES | k.FP_EXCLUDE_FROM_BOM)
    board.Add(f)
    return f
def pad(f,n,x,y,w,h,ls,net=None,hole=0,rounding=0):
    a=k.PAD(f); a.SetNumber(str(n));a.SetPosition(pos(x,y))
    a.SetSize(pos(w,h))
    if hole:
        a.SetAttribute(k.PAD_ATTRIB_PTH if net else k.PAD_ATTRIB_NPTH)
        a.SetDrillSize(pos(hole,hole));a.SetShape(k.PAD_SHAPE_CIRCLE)
    else:
        a.SetAttribute(k.PAD_ATTRIB_SMD)
        a.SetShape(k.PAD_SHAPE_ROUNDRECT)
        a.SetRoundRectRadiusRatio(rounding)
    a.SetLayerSet(ls)
    if net:a.SetNet(net)
    f.Add(a)
def line(start,end,width=.2,layer=k.F_SilkS):
    a=k.PCB_SHAPE(board); a.SetShape(k.SHAPE_T_SEGMENT)
    a.SetStart(pos(*start));a.SetEnd(pos(*end))
    a.SetWidth(mm(width));a.SetLayer(layer);board.Add(a)
def text(x,y,msg,size=1.35,back=False):
    a=k.PCB_TEXT(board)
    a.SetLayer(k.B_SilkS if back else k.F_SilkS);a.SetMirrored(back)
    a.SetText(msg);a.SetPosition(pos(x,y));a.SetTextSize(pos(size,size))
    a.SetTextThickness(mm(max(.15,size*.15)));board.Add(a)
def wire(net,*path):
    for start,end in zip(path,path[1:]):
        t=k.PCB_TRACK(board)
        t.SetStart(pos(*start));t.SetEnd(pos(*end));t.SetWidth(mm(.22))
        t.SetLayer(k.B_Cu);t.SetNet(net);board.Add(t)
def netname(name):
    net=k.NETINFO_ITEM(board,name);board.Add(net);return net
def outline():
    corners=[(0,0),(W,0),(W,H),(0,H),(0,0)]
    for a,b in zip(corners,corners[1:]):line(a,b,.05,k.Edge_Cuts)
    for i,(x,y) in enumerate(mounts):
        pad(fp('H'+str(i+1)),'',x,y,3,3,layers(k.F_Cu,k.B_Cu,k.F_Mask,k.B_Mask),hole=3)
def electrode(d):
    ch=d['electrode'];mod=d['module']
    x,y,w,h,jx,jy=[d[s] for s in ('x','y','width','height','padX','padY')]
    net=netname(mod+'_E'+str(ch))
    f=fp('T'+str(12*int(mod[1:])+ch if mod!='R' else ch))
    f.SetPosition(pos(x,y))
    pad(f,1,x,y,w,h,layers(k.F_Cu),net,rounding=.24)
    pad(f,2,jx,jy,2.3,1.6,layers(k.B_Cu,k.B_Mask),net,rounding=.15)
    sign=2*d['side']-1
    vx=jx+sign*(11 if sign>0 else 9)
    via=k.PCB_VIA(board);via.SetPosition(pos(vx,y));via.SetWidth(k.F_Cu,mm(.68));via.SetDrill(mm(.32))
    via.SetLayerPair(k.F_Cu,k.B_Cu);via.SetNet(net);board.Add(via)
    wire(net,(jx,jy),(jx+sign*1.8,jy),(vx,y))
    text(jx-3.3,jy,str(ch),.90,True)
    # Print guides over the insulated copper.
    for side in [-1,1]:
        yy=y+side*3.8
        line((x-w/2+1.8,yy),(x+w/2-1.8,yy),.16)
    if which=='deck':
        if d['side']:text(x,y,d['function'],1.45)
        else:
            text(15,y,rowNames[(11-ch)//2],1.55)
            for xx in [28,37,46,55,64]:line((xx,y-.8),(xx,y+.8),.45)
    else:
        line((x-.6,y),(x+.6,y),.60)
def markings():
    for c in centers[which]:
        text(c-4,29,'F'+str((c-30)//48+1) if which=='fret' else 'R',1.4,True)
    text(78,87,'ROAM / SIX     '+which.upper()+'    REV A     |     ELECTRODES  11 - 0',1.35,True)
    if which=='fret':
        for i in range(6):
            text(18+24*i,7.3,str(i+1)+' / '+str(i+6)+' / '+str(i+11),1.12)
            text(4.3,18+12*i,rowNames[i],1.05)
        text(40,89,'ROAM    /    06',2)
        text(115,89,'01    +    FRET',1.6)
    else:
        text(37,7,'ROAM    /    06',2)
        text(119,88,'02    +    VOICE',1.6)
        text(39,89,'SWEEP     /     E   A   D   G   B   E',1.25)
        text(130,43,'R  /  6',3.6);text(130,51,'TOUCH   INSTRUMENT',1.1)
        text(130,68,'USB     +     PHONES',1.15)
        for i,x in enumerate(leds):
            text(x,14,['01 / Em','06 / C','11 / G','LOOP'][i],.98)
            f=fp('D'+str(i+1));f.SetPosition(pos(x,7.5))
            for j in [0,1]:
                pad(f,j+1,x+2.54*j-1.27,7.5,1.9,1.9,layers(k.F_Cu,k.B_Cu,k.F_Mask,k.B_Mask),
                    netname('D%d_%s'%(i+1,'AK'[j])),hole=.95)
            text(x-3.5,7.5,'+',1.25,True)
            text(x-3.5,7.5,'+',1.25)
rows=[]
for which in centers:
    board=k.BOARD();board.SetCopperLayerCount(2)
    outline();markings()
    for d in cells(which):
        electrode(d);rows.append(d)
    k.SaveBoard(str(Path('hardware/pcb',which+'.kicad_pcb').absolute()),board)
with open('hardware/electrodes.csv','w',newline='') as out:
    w=csv.DictWriter(out,list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
