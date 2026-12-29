from grid import *
from shapely.geometry import Polygon,Point,LineString,box
from shapely.affinity import rotate
from shapely import STRtree
def verify():
 tr,vi=routes()
 for l in [1,2]:
  objects=[];info=[]
  def put(n,id,obj):objects.append(obj);info.append((n,id))
  for n,k,x,y,w,b,a,ref,num in pads:
   if k+1==l:put(n,ref+'.'+num,rotate(box(x-w/2,y-b/2,x+w/2,y+b/2),a))
  for i,(n,x,y) in enumerate(vi):put(n,'via'+str(i),Point(x,y).buffer(.30))
  if l==1:
   for r,a,b,w in gold:put('gold','gold'+str(r),LineString([pos(r,t) for t in np.linspace(a,b,111)]).buffer(w/2))
  for i,(n,k,x,y,X,Y,w) in enumerate(tr):
   if k==l:put(n,i,LineString([(x,y),(X,Y)]).buffer(w/2))
  tree=STRtree(objects);mn=10;count=0
  for i,o in enumerate(objects):
   n,id=info[i];d=1
   for j in tree.query(o.buffer(.38)):
    nn,ii=info[j]
    if nn==n:
     if i!=j and str(id).startswith('via') and str(ii).startswith('via') and o.distance(objects[j])<.05:print('via collision',n,id,ii)
     continue
    gap=o.distance(objects[j]);d=min(gap,d);mn=min(mn,d)
    if gap<.153 and i<j:
     count+=1
     if count<10:print(n,id,nn,ii,round(gap,4),o.bounds)
   if isinstance(id,int) and n in ['VCC','GND','VIN','LX','BAT']:
    tr[id][-1]=min(.48,max(.16,math.floor((d-.156)*20)*.05+.16))
  print(l,'min gap',mn,'issues',count)
 return tr,vi
if __name__=='__main__':verify()
