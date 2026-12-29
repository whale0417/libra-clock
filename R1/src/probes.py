from pathlib import Path
from collections import Counter
from math import cos,sin,pi
import numpy as np,csv
def triangles(file):
 stl=np.fromfile(file,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
 xyz,idx=np.unique(stl.reshape(-1,3),axis=0,return_inverse=True)
 idx=idx.reshape(-1,3); edges=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]])
 assert set(Counter(map(tuple,np.sort(edges,axis=1))).values())=={2}
 return stl
def check_bore(stl,x,y):
 a=stl[:,0,:2];b=stl[:,1,:2]-a;c=stl[:,2,:2]-a
 det=b[:,0]*c[:,1]-b[:,1]*c[:,0];ok=abs(det)>1.e-10
 for i in range(33):
  dx=x+(0 if i==0 else .55)*cos(i*pi/16)-a[:,0]
  dy=y+(0 if i==0 else .55)*sin(i*pi/16)-a[:,1]
  u=(dx*c[:,1]-dy*c[:,0])[ok]/det[ok]
  v=(dy*b[:,0]-dx*b[:,1])[ok]/det[ok]
  assert not np.any((u>=0)&(v>=0)&(u+v<=1)),(x,y,i)
cover=triangles('CAD/02_Cover.STL')
guide=triangles('FW/Guide/SWD_Guide.STL')
# SW STL export places the lower bounding box corner at (0,0,0).
cover[:,:,:2]-=np.array([50.9,50.9])
guide[:,:,:2]+=np.array([1.1,10.8])
with open('PCB/Placement.csv',encoding='utf16') as f:
 pins=[r for r in csv.reader(f,delimiter='\t') if r[0] in ['TP1','TP2','TP3','TP4','TP5']]
assert len(pins)==5
for r in pins:
 x,y=-float(r[3][:-2]),float(r[4][:-2]);assert r[10]=='B'
 check_bore(cover,x,y);check_bore(guide,x,y)
 print(r[0],x,y,'mm - clear at nominal alignment, 1.10 mm diameter')
