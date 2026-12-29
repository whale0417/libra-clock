import json,math,csv,os,sys
from math import cos,sin,radians,hypot
from pathlib import Path
pins=json.load(open('check/pcb.pins',encoding='utf8'))
cat=json.load(open('check/catalog.json',encoding='utf8'))
parts={};pads=[];gold=[];silk=[];labels=[]
def pos(r,t):return r*sin(radians(t)),r*cos(radians(t))
def rot(x,y,a):
 a=radians(a);return x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)
def add(ref,c,x,y,nets,a=0):
 c='C'+str(c);l=1 if ref.startswith('LED') else 2
 nets=nets.split()
 parts[ref]=[c,x,y,a%360,l,nets]
 ox,oy,(_,pp)=pins[c]
 for num,px,py,r,sh,_ in pp:
  dx,dy=rot(.0254*(px-ox),.0254*(py-oy),a)
  w,h=(2,1.25) if sh[0]=='POLYGON' else (sh[1]*.0254,sh[2]*.0254)
  pads.append([nets[int(num)-1],l-1,x+dx,y+dy,w,h,a+r,ref,num])
def col(j):return 'S'+str(j) if j<5 else 'M'+str(j-5) if j<10 else 'H'
for j,(rad,c,N) in enumerate([(43.5,965804,60),(37.5,965807,60),(29.1,965801,12)]):
 for i in range(N):
  t=360*i/N;k=(i+2)//5%12 if j!=2 else i; off=(i+2)%5+j*5 if j!=2 else 10
  add('LED'+str(1+60*j+i),c,*pos(rad,t),'K%02d '%k+col(off),-90-t)
u='VCC K11 K00 NRST K01 K02 K03 K04 DS0 DS1 DS2 DS3 DS4 K05 K06 GND K07 KEY XO XI K08 K09 SWDIO SWCLK DH DM4 DM3 DM2 DM1 DM0 BOOT K10'
add('U1',3018720,0,24,u)
for i in range(5):
 add('R'+str(i+1),21190,7.5,27.5-1.65*i,'DS%d S%d'%(i,i))
 add('R'+str(i+6),21190,-7.5,26.4-1.65*i,'M%d DM%d'%(i,i))
add('R11',22975,-7.5,18.15,'H DH')
add('R12',25804,-5.8,30.5,'GND BOOT')
add('R13',25804,-.3,31.6,'VCC NRST')
add('C1',14663,-2.8,30,'VCC GND')
add('C2',19702,-5.2,32.1,'VCC GND')
add('C3',14663,.2,33.15,'NRST GND')
add('Y1',1986212,.8,16.9,'XI XO')
add('C4',1647,-1.9,16.9,'GND XI',90)
add('C5',1647,3.5,16.9,'GND XO',90)
add('SW1',26638,0,-28,'KEY GND')
for i,n in enumerate(['VCC','SWDIO','SWCLK','NRST','GND']):add('TP'+str(i+1),172771,-17+2.54*i,14.8,n)
add('TP6',172771,-32,3,'BAT')
add('TP7',172771,-32,-3,'GND')
add('Q1',15127,-33,9,'GND VIN BAT')
add('L1',2826648,-26,16.6,'VIN LX')
add('U2',236802,-20.4,17.5,'GND LX VCC',180)
add('D1',8598,-20.4,20.7,'VCC LX',180)
add('C6',16780,-31.2,14.5,'VIN GND')
add('C7',16780,-16.8,21.1,'VCC GND',90)
add('C8',19702,-16.8,18.1,'VCC GND')
def arc(r,a,b,w=.19):gold.append([r,a,b,w])
for r in [45.4,40.5,34.9,26.35,20.35]:
 for i in range(12):arc(r,i*30+1.1,i*30+28.9,.24 if r in [45.4,20.35] else .20)
for i in range(60):
 t=i*6
 def tick(r,R,w=.16):silk.append([*pos(r,t),*pos(R,t),w])
 tick(32.2 if i%5==0 else 33.4,34.4,.28 if i%5==0 else .16)
 tick(39.35,40,.2 if i%5==0 else .16)
 tick(41.05,41.65,.2 if i%5==0 else .16)
 if i%5==0:
  labels.append([3,*pos(22.8,t),str(i//5 or 12),1.75,.23])
  for s in [-1,1]:
   path=[(1.1*s,31.1),(2.1*s,30.55),(3.9*s,27.95),(5*s,27.35)]
   for p,q in zip(path,path[1:]):silk.append([*rot(*p,-t),*rot(*q,-t),.16])
   silk.append([*rot(1.65*s,29.3,-t),*rot(3.3*s,27.35,-t),.16])
def star(x,y,r):
 for a in range(4):
  for p,q in [((0,r),(.19*r,.19*r)),((.19*r,.19*r),(r,0))]:
   v=rot(*p,90*a);z=rot(*q,90*a);silk.append([x+v[0],y+v[1],x+z[0],y+z[1],.16])
for i in range(12):star(*pos(22.8,15+30*i),.74)
st=[(-12.8,-.7,.72),(-5.3,3.9,1),( .8,9.4,1.4),(9.3,.3,1.3),(7.3,-7.2,.9)]
for i,j in [(0,1),(1,2),(2,3),(3,4),(4,1)]:
 x,y,r=st[i];X,Y,R=st[j];d=hypot(X-x,Y-y);vx=(X-x)/d;vy=(Y-y)/d
 silk.append([x+vx*(r+.3),y+vy*(r+.3),X-vx*(R+.3),Y-vy*(R+.3),.21])
for x,y,r in st:
 star(x,y,r)
for x,y,r in [(-9,-6.2,.85),(11.2,8.9,.6),(-14.5,3.1,.6),(14.6,-2.8,.8),(-2.2,-1.2,.52),(0,14.4,0)]:
 if r:star(x,y,r)
import random
random.seed(72)
for i in range(64):
 x,y=random.uniform(-18,18),random.uniform(-18,18)
 if hypot(x,y)<18.5 and not (abs(x)<8 and abs(y)>10) and all(hypot(x-X,y-Y)>r+.7 for X,Y,r in st):
  silk.append([x,y,x+.04,y,.23 if i%3 else .34])
labels.extend([[3,0,-12.4,'L I B R A',1.86,.24],[3,0,-15.6,'天秤座',1.66,.19]])
silk.extend([[-2.5,13.05,2.5,13.05,.26],[-2.5,13.85,-1.15,13.85,.26],[1.15,13.85,2.5,13.85,.26]])
for i in range(24):
 def zz(j):return (1.33*cos(radians(-30+j*10)),14.515+1.33*sin(radians(-30+j*10)))
 silk.append([*zz(i),*zz(i+1),.26])
for x,y,s,z in [(-32,5,'+',1.4),(-32,-5,'-',1.4),(-36,0,'2xAAA',1.0),(0,-33,'MODE / SET',1.2),(0,-38,'LIBRA   R1',1.5),(-11.92,12.9,'V   D   C   R   G',.88),(0,36,'PY32F030',1.2)]:
 labels.append([4,x,y,s,z,.16])
if __name__=='__main__':
 print(len(parts),len(pads));print([(n,round(x,2),round(y,2)) for n,l,x,y,w,h,a,r,num in pads if r in ('C6','C7','U2','D1','C8')])


