from art import *
navy='#203446'; muted='#53687b'; pale='#e8eef1'; teal='#006b63'; red='#a5402d'; orange='#ffc897'
def label(x,y,t,color=navy,sz=14):
    return text(x,y,t,sz,color,500,'start')
def node(x,y,w,h,t,sub,c=navy):
    return rect(x,y,w,h,9,c)+text(x+w/2,y+h/2-4,t,16,white,700)+text(x+w/2,y+h/2+15,sub,12,white,400)
def page(title,desc,h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="{h}" viewBox="0 0 1180 {h}">'+rect(0,0,1180,h,0,'#f5f8f8')+text(38,54,title,30,navy,700,'start')+label(40,84,desc,muted,16)
a=page('01    /    Wiring the two modules','Rev A    •    3.3 V logic    •    Numbers after T refer to Teensy GPIO    •    Unplug USB before connecting the modules',785)
a+=rect(36,120,514,462,16,pale)+rect(635,120,509,462,16,pale)
a+=label(54,152,'VOICE     /     Right hand',navy,20)+label(656,152,'FRET     /     Left hand',navy,20)
a+=node(55,187,170,61,'USB Micro-B','5 V power + MIDI',teal)
a+=node(55,299,170,80,'T    Teensy 4.0','2 × 14 pins')
a+=path('M 140 248 V 299',navy,3)
a+=node(55,442,170,65,'A    Audio shield','Rev D or D2')
a+=path('M 140 379 V 442',navy,5)+label(151,416,'stack')
a+=path('M 140 507 V 531',navy,3)+text(140,551,'3.5 mm TRS headphones',13,navy)
a+=node(306,186,198,67,'R    MPR121','0x5B   /   ADDR closed',teal)
a+=path('M 405 253 V 336',teal,3)
a+=node(306,443,198,64,'D1 – D4','1 kΩ per anode',navy)
a+=path('M 225 364 H 269 V 475 H 306',navy,2)+label(279,413,'GPIO 2 / 3 / 4 / 5')
a+=label(306,541,'Cathodes to logic GND')
a+=path('M 225 336 H 675',teal,4)+circ(405,336,5,teal)
a+=label(251,305,'SDA 17   /   SCL 16',teal)
a+=label(311,368,'3V3   +   GND   +   SDA   +   SCL',teal)
a+=rect(527,318,129,36,7,navy)+text(591,341,'J1     /     J2',14,white)
a+=node(675,302,165,68,'M    TCA9548A','0x70   /   default')
for i in range(3):
    y=213+123*i
    a+=path(f'M 840 {316+20*i} H {851+5*i} V {y} H 946',teal,2) if i!=1 else path('M 840 336 H 946',teal,2)
    a+=text(902,y-10,'SD'+str(i)+' / SC'+str(i),12,teal)
    a+=node(946,y-32,177,64,f'F{i+1}    MPR121',f'0x5A   /   frets {2*i+1} + {2*i+2}',teal)
a+=label(667,524,'Distribute J2.1 to M and all three VIN pins.')
a+=label(667,548,'Distribute J2.2 to M and all three GND pins.')
a+=label(39,622,'Interconnect   /   match by continuity, ignoring harness colors',navy,17)
a+=label(40,654,'1    3V3       2    GND       3    SDA       4    SCL',teal,16)
a+=label(40,691,'Each sensor E11 … E0 connects to its own row of 12 matching rear PCB lands. Close only R’s address jumper.',navy,16)
a+=label(40,724,'Keep headphone VGND isolated from logic GND. No grounded amplifiers or scope clips on the headphone jack.',red,16)
a+=label(40,753,'See hardware/harness.csv for every connection outside the shield stack and hardware/electrodes.csv for all 48 touch pads.',muted,14)
Path('media/wiring.svg').write_text(a+'</svg>')
b=page('02    /    What goes under each faceplate','Plan view through the faceplates. All coordinates in mm from the top left of each PCB. Mirror left to right when working from behind.',724)
for n,x0 in [('fret',50),('deck',635)]:
    b+=label(x0,140,'01    FRET' if n=='fret' else '02    VOICE',navy,18)
    b+=f'<g transform="translate({x0} 184) scale(3.16)">'
    b+=rect(-3,-3,162,102,6,navy)+rect(.5,.5,155,95,2,'#e4ecef')
    for x,y in mounts:b+=circ(x,y,4,'#bdcbd1')+circ(x,y,1.5,white)
    ex=138 if n=='fret' else 18
    b+=path(f'M {ex} -8 V 12',red,1.5)+rect(ex-4,10,8,1.4,0,navy)
    for i,c in enumerate(centers[n]):
        b+=rect(c,32.76,19.3,33.2,1,teal)
        b+=text(c+10,49,'F'+str(i+1) if n=='fret' else 'R',5)
        b+=text(c+10,56,'MPR',3.2)
        b+=text(c+9.6,28,'x '+str(c),4,navy)
        for m in range(12):
            y=34.03+2.54*m
            b+=rect(c-5,y-.8,2,1.6,.1,'#ae5a29')+path(f'M {c-4} {y} h 5.3','#c48449',.47)
            b+=circ(c+1.3,y,.62,white)
        b+=text(c-9,35,'11',3.3,navy)+text(c-9,63,'0',3.3,navy)
    if n=='fret':
        b+=rect(41,71,31,18,1,navy)+text(56.5,82,'MUX',4.4)
    else:
        b+=rect(116,29,39,38,1,navy)+text(135,45,'AUDIO',4)+text(135,52,'+ T',4)
        b+=path('M 158 19 V 77','#f5f8f8',4)
        b+=text(135,75,'PORTS   →',4,navy)
        for x in leds:b+=circ(x,7.5,1.7,red)
    b+='</g>'
b+=label(40,547,'Sensor cards bond to the PCB back on 5 mm insulating risers. Mux and audio stack attach to the tray floor.',navy,16)
b+=label(40,582,'The 12 short links join by number. Leave the sensor’s extra GND hole out of the electrode row.',teal,16)
b+=label(40,618,'Enclosure stack   /   height above underside',navy,18)
b+=label(40,650,'Floor 2.8     •     Touch modules 17 – 25     •     PCB 30 – 31.6     •     LED maximum 37.1     •     Cap ceiling 38.6',navy,16)
b+=label(40,689,'Simplified component envelopes. Confirm port access, wire bends, fastener heads and adhesive thickness on a dry fit.',muted,15)
Path('media/placement.svg').write_text(b+'</svg>')
