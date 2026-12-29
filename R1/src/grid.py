from layout import *
import numpy as np
W=821;N=W**2;u=.12;h=W//2
def ij(x):return round(x/u)+h
def v(x):return x/u+h
nets=['XO','XI','LX','VIN','BAT','VCC','GND','NRST','BOOT','KEY','SWDIO','SWCLK']+['D'+col(j) for j in range(11)]+['K%02d'%i for i in range(12)]+[col(i) for i in range(11)]
def create():
 grid=np.zeros((2,W,W),np.uint64);via=np.zeros((W,W),np.uint64)
 Y,X=np.mgrid[-h:h+1,-h:h+1]*u;R=np.hypot(X,Y);A=np.degrees(np.arctan2(X,Y))%30
 full=np.uint64(2**64-1)
 grid[:,R>46]=full;via[R>45.5]=full
 for r in set(t[0] for t in gold):
  grid[0,(abs(R-r)<.4)&(A>.13)&(A<29.87)]=full
  via[abs(R-r)<.68]=full
 for n,l,x,y,w,b,a,ref,num in pads:
  rad=hypot(w,b)/2+.8
  sl=np.s_[ij(y-rad):ij(y+rad)+1,ij(x-rad):ij(x+rad)+1]
  xx,yy=rot(X[sl]-x,Y[sl]-y,-a)
  d=np.hypot(np.maximum(abs(xx)-w/2,0),np.maximum(abs(yy)-b/2,0))
  grid[l][sl][d<.26]|=full^np.uint64(1<<nets.index(n));via[sl][d<.5]=full
 for l in [0,1]:
  near=(abs(X-.8)<2.2)&(abs(Y-17)<1.3)
  grid[l,near]|=full^np.uint64(3|(1<<6));via[near]=full
 with open('check/grid.bin','wb') as f:grid.tofile(f);via.tofile(f)
 with open('check/nets.dat','w') as f:
  print(len(nets),file=f)
  for i,name in enumerate(nets):
   pts=[]
   for n,l,x,y,w,b,a,ref,num in pads:
    if n==name:
     if int(grid[l,ij(y),ij(x)])&(1<<i):print('blocked pad',ref,num,name)
     pts.append(l*N+ij(y)*W+ij(x))
   print(len(pts),*pts,file=f)
def routes():
 tr=[];vi=[]
 def xy(p):return (round((p%W-h)*u,4),round(((p%N)//W-h)*u,4))
 for net,line in zip(nets,open('check/routes.dat')):
  a=None;d=None
  for v0 in list(map(int,line.split()))+[-1]:
   if a!=None:
    if d!=v0-b:
     if b!=a:tr.append([net,a//N+1,*xy(a),*xy(b),.16])
     a=b;d=v0-b
    if abs(v0-b)==N and v0!=-1:
     vi.append([net,*xy(b)]);d=None;a=v0
   if v0==-1:a=None;d=None
   elif a==None:a=v0
   b=v0
 return tr,vi
if __name__=='__main__':create()

