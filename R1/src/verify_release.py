from pathlib import Path
import json,csv,collections,zipfile,hashlib,math,struct,re
from layout import *
base=Path('PCB')
sch,pcb=[json.loads(Path('check',k+'.net').read_text(encoding='utf8'))['components'] for k in ('sch','pcb')]
assert sch.keys()==pcb.keys() and len(sch)==167
con=collections.defaultdict(list);bom=collections.defaultdict(list);total=0;ios={}
for key,c in sch.items():
 ref=c['props']['Designator'];b=pcb[key];assert ref==b['props']['Designator'] and c['props']['Footprint']==b['props']['Footprint']
 expected=parts[ref][-1]
 assert len(c['pinInfoMap'])==len(b['pinInfoMap'])==len(expected)
 for i,n in enumerate(expected):
  p=str(i+1);assert n==c['pinInfoMap'][p]['net']==b['pinInfoMap'][p]['net']
  total+=1;con[n].append(ref+'.'+p)
  if ref=='U1':ios[n]=re.search(r'P[ABF]\d+',c['pinInfoMap'][p]['name'])[0] if re.search(r'P[ABF]\d+',c['pinInfoMap'][p]['name']) else '-'
 if not ref.startswith('TP'):bom[parts[ref][0]].append(ref)
def csvout(name,header,rows):
 with (base/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
def txt(s):return [int(v) if v.isdigit() else v for v in re.split('(\d+)',s)]
rows=[]
for c,refs in bom.items():
 item=cat[c];p=item['otherProperty']
 rows.append([c,item['name'] if c!='C15127' else 'AO3401A',p.get('Supplier Footprint'),len(refs),','.join(sorted(refs,key=txt)),p.get('LCSC Part Name',item['description'][:40]) if c!='C15127' else 'P-MOS 反接保护'])
assert sum(r[3] for r in rows)==160
csvout('BOM.csv',['立创编号','型号','封装','用量','位号','规格'],sorted(rows,key=lambda a:txt(a[4])))
csvout('Nets.csv',['网络','MCU IO','端点数','连接端点'],[[n,ios.get(n,''),len(v),', '.join(sorted(v,key=txt))] for n,v in sorted(con.items())])
fw=Path('FW/libra.c').read_text(encoding='utf-8-sig')
def ioarray(key):return re.findall(r'P[ABF]\d+',fw.split(key+'[]={')[1].split('}')[0].replace('(','').replace(')',''))
r,c=ioarray('rows'),ioarray('cols')
assert len(r)==12 and len(c)==11 and len(set(r+c))==23
for i,p in enumerate(r):assert p==ios['K%02d'%i]
for i,p in enumerate(c):assert p==ios['D'+col(i)] and set(parts['R'+str(i+1)][-1])=={col(i),'D'+col(i)}
seen=set()
for t in range(43200):
 for slot in range(3):
  i=t//(1,60,3600)[slot]%(12 if slot==2 else 60);row=i if slot==2 else (i+2)//5%12;cc=10 if slot==2 else slot*5+(i+2)%5
  ref='LED'+str(slot*60+i+1);assert parts[ref][-1]==['K%02d'%row,col(cc)]
  seen.add((row,cc))
assert len(seen)==132
raw=Path('FW/libra.bin').read_bytes()
sp,start=struct.unpack_from('<II',raw);assert sp==0x20002000 and start%2 and start-0x08000000<len(raw)
for zname in ['Gerber_R1.zip','Libra_R1.epro2']:
 with zipfile.ZipFile(base/zname) as z:
  assert z.testzip()==None
  if zname.endswith('.zip'):
   assert z.read('Gerber_TopSolderMaskLayer.GTS').count(b'G02')==60
   assert b'4800000' in z.read('Gerber_BoardOutlineLayer.GKO')
   assert z.read('Gerber_TopPasteMaskLayer.GTP').count(b'D03')==264
  else:
   src=z.read(next(n for n in z.namelist() if n.endswith('.epru'))).decode()
   for doc in src.split('{"type":"DOCHEAD"'):
    if '"docType":"SCH_PAGE"' in doc[:100] or '"docType":"PCB"' in doc[:100]:
     print('project',doc[:66],len([l for l in doc.splitlines() if l.startswith('{"type":"COMPONENT"') and '||{' in l]))
pl=list(csv.reader(open(base/'Placement.csv',encoding='utf16'),delimiter='\t'));assert len(pl)==168
assert {a[0] for a in pl[1:]}==set(parts)
for a in pl[1:]:
 ref=a[0];_,x,y,angle,layer,_=parts[ref]
 assert abs(float(a[3][:-2])-x)<.12 and abs(float(a[4][:-2])-y)<.12,(ref,x,y,a[3:5])
csvout('SMT.csv',pl[0],[a for a in pl[1:] if not a[0].startswith('TP')])
drc=json.loads(Path('check/drc.json').read_text(encoding='utf8'));assert drc==[]
erc=json.loads(Path('check/erc.json').read_text(encoding='utf8'));assert not [e for e in erc if e['type']!='warn']
check=dict(components=len(parts),pins=total,matching_nets=len(con),smt=160,pcb_drc=drc,schematic_warnings=erc,firmware_bytes=len(raw),simulated_seconds=43200,led_combinations=len(seen),bench_tested=False)
print(check);(base/'Checks.json').write_text(json.dumps(check,indent=2,ensure_ascii=False),encoding='utf8')
for k,ext in [('sch','esch'),('pcb','epcb')]: (base/('Libra.'+ext)).write_bytes(Path('check',k+'.final').read_bytes())
