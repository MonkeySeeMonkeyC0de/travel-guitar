"""Run with CadQuery 2.7.0. X to right, PCB Y down maps to CAD -Y."""
import cadquery as q
from layout import *
from pathlib import Path
out=Path('hardware/case')
def box(x,y,z,w,d,h,r=0):
    p=q.Workplane('XY').box(w,d,h,centered=(False,False,False))
    if r:p=p.edges('|Z').fillet(r)
    return p.translate((x,-y-d,z))
def post(x,y,z,r,h):
    return q.Workplane('XY').circle(r).extrude(h).translate((x,-y,z))
def save(p,name):
    assert p.val().isValid() and len(p.solids().vals())==1
    print(name,round(p.val().Volume()/1000,1),'cm3')
    q.exporters.export(p,str(out/(name+'.stl')),tolerance=.035,angularTolerance=.13)
    q.exporters.export(p,str(out/(name+'.step')))
def tray(which):
    # 2.8 floor, 2.55 walls, 0.45 per side PCB pocket. Board bottom z30.
    a=box(-3,-3,0,162,102,31.6,6)
    a=a.cut(box(1.6,1.6,2.8,152.8,92.8,32,3.2))
    a=a.cut(box(-.45,-.45,30,156.9,96.9,3,.65))
    for x,y in mounts:
        a=a.union(post(x,y,2.8,4.15,27.2))
        a=a.cut(post(x,y,19,1.025,12))
    # Anchor and U-shaped cable exit on the top (low E) side.
    e=138 if which=='fret' else 18
    a=a.cut(box(e-4,-4,18,8,7,18))
    for x in [e-3.8,e+3.8]:
        a=a.cut(box(x-.8,9,-1,1.6,3.8,5))
    if which=='deck':
        # Open-end service bay and two tie slots for the stack saddle.
        a=a.cut(box(151,19,2.8,10,58,31))
        # Adhesive-backed electrically insulating foam under the electronics.
        for y in [26,68]:
            a=a.union(box(116,y,2.8,33,2,4))
        a=a.union(box(113,26,2.8,2,44,4))
        for y in [27,69]:
            a=a.cut(box(126.5,y-1.4,-1,5,2.8,10))
    return a
def cover():
    # Print on the roof. Stops sit on case walls, away from PCB and LEDs.
    a=box(-5.5,-5.5,0,167,107,15,8.5)
    a=a.cut(box(-1,-1,2,158,98,14,3))
    a=a.cut(box(-3.5,-3.5,9,163,103,9,6.5))
    # Print-on-roof mapping: flip over X to put this relief at PCB Y=0.
    for x in [18,138]:
        a=a.cut(box(x-5,95,8.8,10,9,8))
    return a
def board(which):
    a=box(0,0,30,W,H,1.6)
    for x,y in mounts: a=a.cut(post(x,y,29,1.5,4))
    if which=='deck':
        for x in leds:
            for delta in [-1.27,1.27]:a=a.cut(post(x+delta,7.5,29,.475,4))
    return a
def check(a,b):
    common=a.val().intersect(b.val()).Volume()
    assert common<.001,common
cap=cover()
save(cap,'travel-cap')
for name in centers:
    a=tray(name);save(a,name+'-tray')
    b=board(name)
    parts=[(a,'tray','darkslategray'),(b,'pcb','midnightblue')]
    for i,c in enumerate(centers[name]):
        parts.append((box(c,32.76,17,19.3,33.2,8),'touch'+str(i),'seagreen'))
    if name=='deck':
        parts.append((box(116,29,6,39,38,21),'audio_stack','steelblue'))
        for i,x in enumerate(leds):
            parts.append((post(x,7.5,31.6,1.9,5.5),'LED'+str(i),'orange'))
    else:
        parts.append((box(41,71,4,31,18,9),'TCA','steelblue'))
    fit=cap.rotate((0,0,0),(1,0,0),180).translate((0,-96,40.6))
    parts.append((fit,'cap','gray'))
    assembly=q.Assembly(name=name)
    for i,(obj,label,color) in enumerate(parts):
        for other,_,_ in parts[:i]:check(obj,other)
        assembly.add(obj,name=label,color=q.Color(.7,.75,.8,.2) if label=='cap' else q.Color(color))
    assembly.export(str(out/(name+'-fit.step')))
# Preflight pilot coupon for thermoplastic screws.
coupon=box(0,0,0,34,11,10,2)
for i in range(3):coupon=coupon.cut(post(6+i*11,5.5,1,(1.95+i*.10)/2,10))
save(coupon,'screw-test')
