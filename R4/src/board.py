"""Check R4 routing from R3 preflight inputs in memory. No project creation or editor writes."""
import re,zipfile,json,math,hashlib,collections
from pathlib import Path
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
root=Path(__file__).resolve().parents[1]
src=zipfile.ZipFile(root.parent/'R3_原理图优化/Libra_R3_Schematic.epro2')
full=src.read('星轨钟.epru').decode()
a=full.rindex('{"type":"DOCHEAD"',0,full.index('"docType":"PCB"'))
b=full.index('{"type":"DOCHEAD"',a+1)
def records(doc):
 for l in doc.splitlines():
  if l:
   h,p=l[:-1].split('||',1)
   yield json.loads(h),json.loads(p or "{}"),l+'\n'
verified=zipfile.ZipFile(root.parent/'R3_打样前检查/PCB/Libra_R3.epro2').read('星轨钟.epru').decode()
v=verified.rindex('{"type":"DOCHEAD"',0,verified.index('"docType":"PCB"'))
orig=list(records(verified[v:verified.index('{"type":"DOCHEAD"',v+1)]))
ticket=max(map(int,re.findall(r'"ticket":(\d+)',full)))
def encode(h,p):
 return '||'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in [h,p])+'|\n'
def new(kind,p):
 global ticket
 ticket+=1
 return encode(dict(type=kind,ticket=ticket,id=hashlib.sha256(('libra-r4-'+str(ticket)).encode()).hexdigest()[:16]),p)
def mil(x):return round(x/.0254,4)
def mm(x):return round(x*.0254,5)
def xy(p):return [tuple(mm(p[z+k]) for k in 'XY') for z in ('start','end')]
origin=Point(0,0)
mods={'SWCLK':(-4.36,8.80),'NRST':(4.24,7.0),'KEY':(-5.65,9.45),'SWDIO':(-4.98,9.1)}
paths={};out=[];silk=0
for h,p,l in orig:
 k=h['type']
 if not p:out.append(l);continue
 if k=='POURED':continue
 if k=='POUR':
  p['path'].append(['CIRCLE',0,0,mil(4.10)])
  l=encode(h,p)
 if k=='LINE' and p['netName'] in mods and p['layerId']==2:
  (x,y),(u,v)=xy(p)
  if x==u and y>10 and v<-17:
   net=p['netName']
   nx,ny=mods[net]
   mid=ny-abs(nx-x)
   pts=[(p['startX'],p['startY']),(p['startX'],mil(ny)),(mil(nx),mil(mid)),(mil(nx),-mil(mid)),(p['endX'],-mil(ny)),(p['endX'],p['endY'])]
   paths[net]=[[mm(x),mm(y)] for x,y in pts]
   for j,((sx,sy),(ex,ey)) in enumerate(zip(pts,pts[1:])):
    pp=dict(p,startX=sx,startY=sy,endX=ex,endY=ey)
    # retain original id at the connector end for teardrop references
    out.append(encode(h,pp) if j==4 else new(k,pp))
   continue
 if k=='POLY' and p['layerId']==3:
  t=p['path']
  if len(t)==5 and t[2]=='L':
   seg=LineString([t[:2],t[-2:]])
   if seg.distance(origin)<mil(4.10):
    silk+=1
    for q in getattr(seg.difference(origin.buffer(mil(4.10),quad_segs=96)),'geoms',[]):
     if q.length>5:
      out.append(new('POLY',dict(p,path=[*map(lambda z:round(z,4),q.coords[0]),'L',*map(lambda z:round(z,4),q.coords[-1])])))
    continue
 out.append(l)
assert set(paths)==set(mods)
pad=next(p for h,p,l in records(full) if h['type']=='PAD' and p.get('hole') and p['plated'])
d=mil(3.4)
out.append(new('PAD',dict(pad,partitionId='',netName='',num='',centerX=0,centerY=0,padAngle=0,plated=False,locked=True,
 hole=dict(holeType='ROUND',width=d,height=d),defaultPad=dict(padType='ELLIPSE',width=d,height=d),zIndex=-1)))
def metadata(text):
 # Populate missing non-electrical display defaults in legacy R3 records.
 def fix(match):
  h,p=match.group(0)[:-1].split('||',1)
  if not p:return match.group(0)
  k=json.loads(h)['type']; obj=json.loads(p)
  field,value={'PREFERENCE':('preferenceConfig',''),'TEXT':('strikeout',False),'PRIMITIVE':('display',True)}[k]
  if field in obj:return match.group(0)
  obj[field]=value
  return h+'||'+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'|'
 return re.sub(r'^\{"type":"(?:PRIMITIVE|PREFERENCE|TEXT)".*?\|$',fix,text,flags=re.M)
board=metadata(''.join(out))
rev=list(records(board))
for k in ['COMPONENT','PAD_NET','VIA','TEARDROP','NET']:
 assert [l for h,p,l in orig if h['type']==k]==[l for h,p,l in rev if h['type']==k]
def ends(doc):
 c=collections.Counter()
 for h,p,l in doc:
  if h['type']=='LINE' and p:
   for pt in xy(p):c[p['layerId'],p['netName'],pt]+=1
 return {v for v,w in c.items() if w%2}
assert ends(orig)==ends(rev)
clear={}
for net,pts in paths.items():
 geom=LineString(pts).buffer(.08)
 ds=[]
 for h,p,l in rev:
  if not p or p.get('netName')==net:continue
  if h['type']=='LINE' and p['layerId']==2:
   g=LineString(xy(p)).buffer(mm(p['width'])/2)
  elif h['type']=='VIA':g=Point(mm(p['centerX']),mm(p['centerY'])).buffer(mm(p['viaDiameter'])/2)
  else:continue
  ds.append((round(geom.distance(g),4),p['netName']))
 clear[net]=min(ds)
 assert clear[net][0]>=.15,(net,clear)
print(paths,clear,silk)
res=dict(hole_mm=3.4,NPTH=True,pour_cutout_radius_mm=4.1,bottom_paths_mm=paths,min_clearance_other_bottom_lines_and_vias_mm=clear,
 original_odd_endpoints_unchanged=True,unchanged=['COMPONENT','PAD_NET','VIA','TEARDROP','NET'],silk_clipped=silk,
 validation='See EDA_R4.json for saved PCB_R4 native checks')
(root/'Verification/board.json').write_text(json.dumps(res,indent=2))
