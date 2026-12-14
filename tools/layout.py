"""ROAM / SIX revision A. Top view in mm. X right, Y down."""
W,H=156,96
mounts=[(x,y) for x in (5,78,151) for y in (5,91)]
centers={'fret':[30,78,126],'deck':[78]}
leds=[106,117,128,139]
rowNames=['E2','A2','D3','G3','B3','E4']
keys=['BANK','TONE','LOOP','KILL','VOL -','VOL +']
def cells(which):
    for unit,c in enumerate(centers[which]):
        for s in range(6):
            for half in (0,1):
                ch=11-2*s-half
                col=unit*2+half
                if which=='fret':
                    x,w=18+24*col,19
                    label=f'F{1+col}-{rowNames[s]}'
                elif half:
                    x,w=93,21
                    label=keys[s]
                else:
                    x,w=40,61
                    label='PICK-'+rowNames[s]
                yield dict(module=('F'+str(unit+1) if which=='fret' else 'R'),electrode=ch,
                           function=label,x=x,y=18+12*s,width=w,height=8.6,
                           padX=c-4,padY=round(48+(5.5-ch)*2.54,2),side=half)
