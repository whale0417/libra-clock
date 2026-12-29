from seed import *
from check import *
from copy import deepcopy
import hashlib,collections
def uid(s):return hashlib.sha256(('Libra-R1-'+str(s)).encode()).hexdigest()[:16]
def enc(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def parse(s):return [[json.loads(t) for t in line.rstrip('|').split('||',1)] for line in s.splitlines() if line]
def mm(x):return round(x/.0254,5)
def init(k):
 global seeddata,data,pinmap,kind
 kind=k;seeddata=parse(f(k+'.seed').read_text(encoding='utf8'));data=parse(f(k+'.orig').read_text(encoding='utf8'))
 pinmap=json.loads(f(k+'.pins').read_text(encoding='utf8'))
def save():
 for i,(h,v) in enumerate(data):
  if i:h['ticket']=i
 src='|\n'.join(enc(h)+'||'+enc(v) for h,v in data)
 Path('PCB/Libra.'+('epcb' if kind=='pcb' else 'esch')).write_text(src,encoding='utf8')
 print('source',kind,len(src),collections.Counter(h['type'] for h,v in data))
def put(t,b,id=None):
 id=id or uid(kind+str(len(data))+t)
 data.append([dict(type=t,id=id),b]);return id
def comp(ref,X,Y):
 c,x,y,a,l,ns=parts[ref];ox,oy,(old,pins)=pinmap[c];new=uid(kind+ref)
 for h,v in seeddata:
  t=h['type'];v=deepcopy(v);id=h.get('id','')
  if t=='COMPONENT' and id==old:
   v.update(x=X,y=Y)
   if kind=='pcb':
    v.update(angle=a)
    v['attrs']['Unique ID']=uid(ref)
    if ref.startswith('TP'):v['attrs']['Add into BOM']='no'
    if ref=='Q1':v['attrs']['Name']='AO3401A'
    v['pinSwapInfo']={k.replace(old,new):b for k,b in v['pinSwapInfo'].items()}
   put(t,v,new)
  elif t=='ATTR' and v.get('parentId')==old:
   key=v['key'];v['parentId']=new
   if key=='Designator':v['value']=ref
   if key=='Unique ID':v['value']=uid(ref)
   if kind=='pcb':
    v.update(x=None,y=None,valueVisible=False)
    put(t,v,id.replace(old,new))
   else:
    if key=='Name':
     v['valueVisible']=not ref.startswith(('LED','TP'))
     if ref.startswith(('R','C','L')):v['value']=cat[c]['otherProperty'].get('Value',{'C2826648':'47uH'}.get(c))
     if ref=='Y1':v['value']='32.768kHz'
     if not ref.startswith(('R','C','L1','Y')):v['value']=cat[c]['otherProperty'].get('Manufacturer Part') or 'AO3401A'
     v.update(x=X,y=Y+13,align='CENTER_MIDDLE',fontSize=6)
     if ref=='U1':v['y']=Y+93
     if ref=='U2':v.update(x=X+24,y=Y+29)
     if ref=='Q1':v.update(x=X+27,y=Y+10)
    if key=='Designator':
     v.update(x=X,y=Y-12,align='CENTER_MIDDLE',fontSize=6)
     if ref=='U1':v['y']=Y-92
     if ref=='U2':v.update(x=X+24,y=Y-27)
     if ref=='Q1':v.update(x=X+27,y=Y-9)
    if key=='Add into BOM' and ref.startswith('TP'):v['value']='no'
    put(t,v)
  elif t=='PAD_NET' and old in id:
   p=int(json.loads(id)[2]);v['padNet']=ns[p-1];put(t,v,id.replace(old,new))
def base(l):return dict(partitionId='',groupId=0,layerId=l,locked=False,zIndex=-1)
def line(l,x,y,X,Y,w,n='',ang=0):
 d=dict(**base(l),netName=n,startX=mm(x),startY=mm(y),endX=mm(X),endY=mm(Y),width=mm(w))
 if l>2 or ang:
  put('POLY',dict(**base(l),netName='',width=mm(w),path=[mm(x),mm(y)]+(['ARC',ang] if ang else ['L'])+[mm(X),mm(Y)]));return
 if ang:d['angle']=ang
 put('ARC' if ang else 'LINE',d)
def circ(l,x,y,r,w):
 put('POLY',dict(**base(l),netName='',width=mm(w),path=['CIRCLE',mm(x),mm(y),mm(r),1]))
def pcb():
 init('pcb')
 tr,vi=verify()
 for n in ['']+nets:
  for h,v in seeddata:
   if h['type'] in ('NET','RULE_SELECTOR') and 'GND' in h['id']:put(h['type'],v,h['id'].replace('GND',n))
 for ref,(c,x,y,a,l,ns) in parts.items():comp(ref,mm(x),mm(y))
 for n,l,x,y,X,Y,w in tr:line(l,x,y,X,Y,w,n)
 for n,x,y in vi:
  v=deepcopy(next(v for h,v in seeddata if h['type']=='VIA'))
  v.update(netName=n,centerX=mm(x),centerY=mm(y),holeDiameter=mm(.30),viaDiameter=mm(.60));put('VIA',v)
 circ(11,0,0,48,.1)
 for r,a,b,w in gold:
  for l in [1,5]:line(l,*pos(r,a),*pos(r,b),w if l==1 else w+.07,'',a-b)
 for seg in silk:line(3,*seg)
 for x,y,r in st:circ(3,x,y,r+.32,.16)
 for l,x,y,t,z,w in labels:
  put('STRING',dict(**base(l),x=mm(x),y=mm(y),text=t,fontFamily='default' if t!='天秤座' else 'Microsoft YaHei',fontSize=mm(z),strokeWidth=mm(w),bold=0,italic=0,origin='CENTER_MIDDLE',angle=0,reverse=False,expansion=0,mirror=l==4,specialColor=None))
 save()
def wire(n,pts,label=None):
 id=put('WIRE',dict(zIndex=10))
 for (x,y),(X,Y) in zip(pts,pts[1:]):
  if (x,y)!=(X,Y):put('LINE',dict(fillColor=None,fillStyle=None,strokeColor=None,strokeStyle=None,strokeWidth=None,startX=x,startY=y,endX=X,endY=Y,lineGroup=id))
 for h,v in seeddata:
  if h['type']=='ATTR' and v['key'] in ['NET','Relevance']:
   v=deepcopy(v);v['parentId']=id
   if v['key']=='NET':
    v.update(value=n,valueVisible=bool(label))
    if label:v.update(x=label[0],y=label[1],align='CENTER_MIDDLE',fontSize=6)
   put('ATTR',v)
def sch():
 init('sch')
 for j in range(11):
  x=80+j*75
  wire(col(j),[(x+30,50)]+[(x+30,70+i*35) for i in range(12)],(x+30,41))
  for i in range(12):
   y=70+i*35
   ref='LED'+str((i*5+j%5-2)%60+1+(60 if j>=5 else 0) if j<10 else 121+i)
   assert parts[ref][-1]==['K%02d'%i,col(j)]
   comp(ref,x,y)
   wire(col(j),[(x+20,y),(x+30,y)])
   wire('K%02d'%i,[(x-20,y),(x-30,y),(x-30,y+15)])
 for i in range(12):
  y=85+i*35;wire('K%02d'%i,[(35,y)]+[(50+75*j,y) for j in range(11)],(32,y-6))
 def block(ref,x,y):
  comp(ref,x,y);c=parts[ref][0];ox,oy,(_,pp)=pinmap[c]
  for num,px,py,angle,_,_ in pp:
   xx=x+px-ox;yy=y-py+oy
   dx=round(cos(radians(angle)));dy=-round(sin(radians(angle)))
   n=parts[ref][-1][int(num)-1]
   wire(n,[(xx,yy),(xx+dx*30,yy+dy*20)],(xx+dx*21,yy+dy*23-4))
 block('U1',1000,145)
 for i in range(13):block('R'+str(i+1),935+(i//7)*125,280+i%7*35)
 for i,ref in enumerate('TP6 Q1 L1 U2 D1 C6 C7 C8'.split()):block(ref,75+140*i,530)
 for i,ref in enumerate('C1 C2 C3 Y1 C4 C5 SW1'.split()):block(ref,80+145*i,600)
 for i,ref in enumerate('TP1 TP2 TP3 TP4 TP5 TP7'.split()):block(ref,95+i%3*125,680+i//3*60)
 for h,v in data[34:]:
  for key in ['y','startY','endY']:
   if v.get(key)!=None:v[key]-=825
 save()
if __name__=='__main__':
 for k in sys.argv[1:]:{'sch':sch,'pcb':pcb}[k]()



