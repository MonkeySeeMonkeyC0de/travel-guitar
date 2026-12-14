"""Compare fabrication exports to sensor addresses, PCB contacts and mount geometry."""
import csv,re,sys,struct,zipfile,collections,math
from pathlib import Path
sys.path.insert(0,'tools')
import layout as L
root=Path('hardware')
def readcsv(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
a=readcsv('electrodes.csv')
assert len(a)==48
for mod in ['F1','F2','F3','R']:
    group=[r for r in a if r['module']==mod]
    assert sorted(int(r['electrode']) for r in group)==list(range(12))
    for r in group:
        i=11-int(r['electrode']);s=i//2
        note=['E2','A2','D3','G3','B3','E4'][s]
        if mod=='R': expected=['BANK','TONE','LOOP','KILL','VOL -','VOL +'][s] if i%2 else 'PICK-'+note
        else: expected=f'F{2*int(mod[1])-1+i%2}-{note}'
        assert expected==r['function']
        assert abs(float(r['padY'])-34.03-i*2.54)<1e-5
h={r['net']:set(r['terminals'].split()) for r in readcsv('harness.csv')}
assert sum(map(len,h.values()))==len(set().union(*h.values()))
for i in range(3):
    assert h[f'F{i+1}D']=={f'M.SD{i}',f'F{i+1}.SDA'}
    assert h[f'F{i+1}C']=={f'M.SC{i}',f'F{i+1}.SCL'}
assert 'T.17' in h['DATA'] and 'T.16' in h['CLOCK']
def flashes(text):
    return {(int(x)/1e6,-int(y)/1e6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D03',text)}
for board in ['fret','deck']:
    rows=list(L.cells(board))
    with zipfile.ZipFile(root/'fab'/(board+'.zip')) as z:
        assert len(z.namelist())==9
        def export(suffix):return z.read(board+'-'+suffix).decode()
        drills=set((float(x),-float(y)) for x,y in re.findall(r'X([\d.]+)Y(-?[\d.]+)',export('NPTH.drl')))
        assert drills==set(L.mounts)
        electrodes={(r['x'],r['y']) for r in rows}
        assert electrodes<=flashes(export('F_Cu.gtl'))
        assert not electrodes & flashes(export('F_Mask.gts'))
        assert {(r['padX'],r['padY']) for r in rows}<=flashes(export('B_Mask.gbs'))
        assert len(re.findall('^X',export('PTH.drl'),re.M))==len(rows)+(8 if board=='deck' else 0)
for f in (root/'case').glob('*.stl'):
    data=f.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert len(data)==84+50*n
    edges=collections.Counter()
    for t in range(n):
        p=[struct.unpack_from('<fff',data,96+t*50+12*j) for j in range(3)]
        for i in range(3): edges[(p[i],p[(i+1)%3])]+=1
    assert all(a!=b and n==1 and edges[b,a]==1 for (a,b),n in edges.items()),f
    print(f,n,'triangles, closed oriented edges')
print('Hardware checks passed. BOM target USD %.2f'%sum(float(r['USD_each_est'])*int(r['Qty']) for r in readcsv('bom.csv')))
# Check completed PCB links, using KiCad 9's S-expressions. Both a correct
# logical net and the exact two endpoint positions are required for each link.
for board in ('fret','deck'):
    data=(root/'pcb'/(board+'.kicad_pcb')).read_text()
    nets={name:int(idx) for idx,name in re.findall(r'\(net (\d+) "([A-Z0-9_]+)"\)',data)}
    features=collections.defaultdict(list)
    for typ,block in re.findall(r'\n\t\((via|segment)\n(.*?)\n\t\)',data,re.S):
        net=int(re.search(r'\(net (\d+)\)',block)[1])
        coords=[tuple(float(q) for q in p) for p in re.findall(r'\((?:at|start|end) ([\d.]+) ([\d.]+)\)',block)]
        features[net].append((typ,coords))
    for r in L.cells(board):
        name=r['module']+'_E'+str(r['electrode'])
        parts=features[nets[name]]
        assert len(parts)==3,name
        via,=[p[0] for typ,p in parts if typ=='via']
        assert abs(via[0]-r['x'])<r['width']/2 and via[1]==r['y']
        ends=collections.Counter(pt for typ,p in parts if typ=='segment' for pt in p)
        assert {k for k,v in ends.items() if v==1}=={via,(r['padX'],r['padY'])}
print('PASS all 48 routed electrode links')
