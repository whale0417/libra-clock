"""R4, mm. +Z is towards the rear; +X to the right when looking at the rear."""
from pathlib import Path
from math import pi,sqrt
from itertools import combinations
import json,numpy as np,trimesh,os
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Ax1,gp_Trsf,gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def cyl(r,z,h,x=0,y=0):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r,h-z).Shape()
def box(x,y,w,d,z,h):return BRepPrimAPI_MakeBox(gp_Pnt(x-w/2,y-d/2,z),w,d,h-z).Shape()
def move(s,x=0,y=0,z=0,angle=0):
 t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(),gp_Dir(0,0,1)),angle)
 t.SetTranslationPart(gp_Vec(x,y,z))
 return BRepBuilderAPI_Transform(s,t,True).Shape()
def boolean(f,s,*args):
 for a in args:
  op=f(s,a)
  assert op.IsDone()
  s=op.Shape()
 return s
def cut(a,*args):return boolean(BRepAlgoAPI_Cut,a,*args)
def fuse(a,*args):return boolean(BRepAlgoAPI_Fuse,a,*args)
def solids(s):
 e=TopExp_Explorer(s,TopAbs_SOLID);out=[]
 while e.More():out.append(e.Current());e.Next()
 return out
def volume(s):
 p=GProp_GProps();BRepGProp.VolumeProperties_s(s,p);return p.Mass()
def step(name,items):
 w=STEPControl_Writer()
 for item in items:assert w.Transfer(item,STEPControl_AsIs)==IFSelect_RetDone
 path='CAD/'+name+'.step'
 assert w.Write(path)==IFSelect_RetDone
 assert len(read(path))==len(items)
def read(p):
 r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone;r.TransferRoots()
 return solids(r.OneShape())
report={}
def export(s,name,flip=False):
 assert BRepCheck_Analyzer(s).IsValid() and len(solids(s))==1,name
 step(name,[s])
 mesh=BRepMesh_IncrementalMesh(s,.014,False,.09,True);assert mesh.IsDone()
 w=StlAPI_Writer();w.ASCIIMode=False
 path='STL/'+name+'.stl';assert w.Write(s,path)
 m=trimesh.load(path)
 if flip:m.apply_transform(trimesh.transformations.rotation_matrix(pi,[1,0,0]))
 m.apply_translation([0,0,-m.bounds[0,2]])
 m.export(path)
 m=trimesh.load(path)
 assert m.is_volume and m.body_count==1 and abs(m.volume/volume(s)-1)<.002,name
 report[name]=dict(size_mm=m.extents.round(3).tolist(),volume_mm3=round(volume(s),2),single_closed_mesh=True)
_,_,button,pcb,holder,cell1,cell2=read('../R3_打样前检查/CAD/Libra_R2.STEP')
A=52.1/sqrt(2)
axes=[(x,y) for x in (-A,A) for y in (-A,A)]
# Standard candidate M3 insert OD 4.2 L5. Coupon checks pilot before installing.
pilot=2.0
frame=cut(cyl(55.9,0,18),cyl(46,-1,2),cyl(48.3,1.6,19),*[cyl(pilot,11,19,x,y) for x,y in axes])
export(frame,'01_Frame')
export(button,'03_Button')
coupon=cut(box(0,0,28,9,0,9),*[cyl(r,2,10,x,0) for r,x in zip([1.9,2,2.1],[-9,0,9])],cyl(1.2,-1,10,-14,0))
export(coupon,'00_Insert_Test')
def cover(center):
 plate=cut(cyl(55.7,18,20.4),*[cyl(1.8,17,21,x,y) for x,y in axes])
 rim=cut(cyl(47.85,3.55,18.1),cyl(46.1,3,19))
 body=fuse(plate,rim,cyl(5.1,6.65,18.2,0,-28))
 body=cut(body,cyl(3.05,6,21,0,-28),box(0,-18.15,16,5.4,17,21),move(box(0,0,2.6,2.6,17,21),7.94,-18.15,angle=pi/4))
 # Inner guides stop short of the PCB. Space the tabs for wire escape and servicing.
 ribs=[box(0,y,42,1.6,6.6,18.2) for y in (-13.15,13.15)]
 ribs.extend(box(x,y,1.6,5,6.6,18.2) for x in (-27.65,27.65) for y in (-8.4,8.4))
 if center:
  ribs=[move(r,-23,angle=pi/2) for r in ribs]
  body=cut(fuse(body,cyl(4,3.2,18.2)),cyl(pilot,3,10.2))
 return fuse(body,*ribs)
for center in (False,True):
 tag='R4_M3' if center else 'R3'
 c=cover(center);export(c,'02_Cover_'+tag,True)
 board=cut(pcb,cyl(1.7,0,4)) if center else pcb
 items={'frame':frame,'cover':c,'button':button,'pcb':board}
 for name,s in zip(['holder','cell1','cell2'],[holder,cell1,cell2]):
  items[name]=move(s,-23,angle=pi/2) if center else s
 for j,(x,y) in enumerate(axes):
  items['screw'+str(j)]=fuse(cyl(1.5,12.4,20.4,x,y),cyl(2.85,20.4,22.1,x,y))
 if center:
  items['washer']=cut(cyl(3.5,1.1,1.6),cyl(1.65,1,2))
  items['center']=fuse(cyl(1.5,1.1,9.1),cyl(2.85,-.6,1.1))
 # Slim SWD plug to full seating depth.
 plug=box(0,-18.15,13,3.2,5.7,24)
 checks={}
 for (nm,a),(nn,b) in combinations(list(items.items())+[('plug',plug)],2):
  if nn=='plug' and nm=='pcb':continue
  if (nm.startswith('screw') or nn.startswith('screw')) and nm not in ('frame','cover'):continue
  inter=volume(boolean(BRepAlgoAPI_Common,a,b))
  checks[nm+' x '+nn]=round(inter,6)
  assert abs(inter)<.0001,(nm,nn,inter)
 report[tag]=checks
 step('Assembly_'+tag,list(items.values()))
Path('Verification/mechanical.json').write_text(json.dumps(report,indent=2))
print(report.keys())
