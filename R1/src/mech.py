from sw_connect import create_empty_dispatch_variant,connect_solidworks,new_document,save_document,get_com_member,open_document
from sw_part import sketch,sketch_circle,sketch_line,sketch_arc,sketch_rectangle,extrude_boss,extrude_cut,extrude_midplane
from sw_export import export_to_step,export_to_stl
from sw_review import run_review
from sw_assembly import add_component,apply_component_transform_x,get_interference_detection,get_components
from sw_appearance import set_document_appearance,verify_appearance,set_feature_appearance
from pathlib import Path
import sys,os,math,json
sw=connect_solidworks(2025)[0]
root=Path('CAD').resolve(); pre=root/'review'
def mm(x):return x*.001
def circle(r,x=0,y=0):
 assert sketch_circle(model,mm(x),mm(y),mm(r)) is not None
def ring(R,r,x=0,y=0):circle(R,x,y);circle(r,x,y)
def rect(x,y,w,h):
 assert sketch_rectangle(model,mm(x),mm(y),mm(w),mm(h)) is not None
def segment(p,q):
 assert sketch_line(model,*map(mm,p+q)) is not None
def poly(pts):
 for p,q in zip(pts,pts[1:]+pts[:1]):segment(p,q)
def feature(label,func,z,z2,mode='boss',plane='Front Plane',merge=True):
 with sketch(model,plane) as s:
  sm=model.SketchManager;val=sm.AddToDB;sm.AddToDB=True
  try:func()
  finally:sm.AddToDB=val
 if mode=='boss':feat=extrude_boss(model,s,mm(z2-z),direction=False,merge=merge,start_offset=mm(z))
 elif mode=='cut':feat=extrude_cut(model,s,mm(z2),direction=True,both_directions=True)
 else:feat=extrude_midplane(model,s,mm(z2))
 assert feat is not None,label
 feat.Name=label
 print(label,flush=True)
 return feat
def new():
 global model
 model=new_document(sw,'part',max_documents=22)
def finish(name,color,stl=True):
 if color:
  set_document_appearance(model,color)
  assert verify_appearance(model,color)['ok']
 model.ClearSelection2(True);model.ForceRebuild3(False);model.ViewZoomtofit2()
 path=str(root/(name+('.SLDPRT' if color else '.SLDASM')))
 assert save_document(model,path)
 files=[path]
 if stl:
  path=str(root/(name+'.STL'));assert export_to_stl(model,path);files.append(path)
 if not color or stl:
  path=str(root/(name+'.STEP'));assert export_to_step(model,path);files.append(path)
 assert all(os.path.getsize(p)>100 for p in files)
 report,_=run_review(model,str(pre),basename=name,expected_outputs=files)
 if name in ['02_Cover','04_PCB_REF','Libra_R1']:
  from sw_review import save_preview
  save_preview(model,str(pre/(name+'_back.bmp')),'back')
 print(name,report['evaluation'],flush=True)
def front():
 new()
 feature('前挡边 2 mm',lambda:ring(51,46),0,1.6)
 feature('板槽内径 96.6',lambda:ring(51,48.3),1.6,18.4)
 feature('双侧释放窗',lambda:[rect(-7.25,y,3.7,7) for y in (49,-49)],0,5.6,'cut','Right Plane')
 finish('01_Bezel','#353d4a')
def rail():
 for s in (1,-1):
  p=[]
  for r in (46.25,47.95):
   y=math.sqrt(r*r-7.4**2)
   a=(7.4*s,-s*y);b=(7.4*s,s*y)
   assert sketch_arc(model,0,0,*map(mm,a+b),1) is not None
   p.append((a,b))
  for i in (0,1):segment(p[0][i],p[1][i])
def tabs():
 for s in [-1,1]:
  poly([(-18.65,s*46.15),(-18.65,s*47.73),(-8.7,s*47.73),(-8.7,s*48.78),(-7.8,s*48.78),(-6.45,s*47.73),(-4.5,s*47.73),(-4.5,s*46.15)])
def back():
 new()
 feature('后盖基板',lambda:circle(50.9),18.4,20.4)
 feature('按键导筒',lambda:circle(4.8,0,-28),6.65,18.5)
 feature('按键滑孔',lambda:circle(3.1,0,-28),0,25,'cut')
 feature('分段压圈',rail,3.4,18.6)
 feature('弹扣及导入斜面',tabs,0,9,'mid','Right Plane')
 feature('电池盒长边限位',lambda:[rect(0,y,52,1.4) for y in [-13.2,13.2]],5.0,18.5)
 feature('电池盒止挡及出线口',lambda:[rect(-27.7,0,1.4,23),rect(27.7,-8,1.4,7),rect(27.7,8,1.4,7)],5,18.5)
 feature('电池盒背部缓冲垫座',lambda:[rect(x,0,3,15) for x in [-21,21]],17.2,18.5)
 feature('SWD 烧录通窗 尖端指向 TP1',lambda:poly([(3.92,12.30),(19.92,12.30),(21.62,14.80),(19.92,17.30),(3.92,17.30)]),0,26,'cut')
 finish('02_Cover','#475466')
def button():
 new()
 feature('防脱凸缘',lambda:circle(4.18,0,-28),5.45,6.65)
 feature('按钮柱',lambda:circle(2.75,0,-28),6.65,21.6)
 finish('03_Button','#e4ad64')
def board():
 new()
 feature('PCB 96x1.6',lambda:circle(48),1.6,3.2)
 feature('开关 4x3x2',lambda:rect(0,-28,4,3),3.2,5.2)
 feature('主控占位',lambda:rect(0,24,9,9),3.2,4.8)
 feature('功率电感占位',lambda:rect(26,16.6,4.5,4.5),3.2,6)
 feature('升压与晶振占位',lambda:[rect(20.4,17.5,3.2,3),rect(20.4,20.7,4.4,1.9),rect(33,9,3,3),rect(-.8,16.9,3.2,1.5)],3.2,4.65)
 feature('电池焊点',lambda:[rect(32,y,2,1.25) for y in [-3,3]],3.2,3.7)
 def leds():
  for r,n in [(43.5,60),(37.5,60),(29.1,12)]:
   for i in range(n):
    t=i*2*math.pi/n;u,v=math.sin(t),math.cos(t)
    poly([((r+y)*u+x*v,(r+y)*v-x*u) for x,y in [(-.4,-.8),(.4,-.8),(.4,.8),(-.4,.8)]])
 ft=feature('132 LED 占位',leds,.8,1.6)
 set_feature_appearance(ft,'#d6c28a')
 pad=feature('SWD 2.54mm x 5',lambda:[rect(17-2.54*i,14.8,2,1.25) for i in range(5)],3.2,3.24)
 set_feature_appearance(pad,'#f5c566')
 finish('04_PCB_REF','#13336a',False)
def holder():
 new()
 feature('双节 AAA 盒底',lambda:rect(0,0,53,24),3.8,5)
 feature('侧壁',lambda:[rect(0,y,53,1.1) for y in (-11.45,11.45)],5,16.8)
 feature('端壁与导线避位',lambda:[rect(-25.5,0,2,22),rect(25.5,7,2,8),rect(25.5,-7,2,8)],5,16.8)
 feature('电池分隔',lambda:rect(0,0,49,.6),5,10)
 finish('05_Holder_REF','#565961',False)
def cells():
 new()
 feature('AAA 外形包络',lambda:[circle(5.25,-10.35,y) for y in [-5.6,5.6]],0,44.5,'mid','Right Plane')
 finish('06_AAA_REF','#c99d59',False)
def assemble():
 global model
 paths=sorted(root.glob('0?_*.SLDPRT'));assert len(paths)==6
 model=new_document(sw,'assembly',max_documents=22)
 for p in paths:
  c=add_component(model,str(p),sw=sw);assert c is not None,p
  assert apply_component_transform_x(c,0,0,0)
  model.ClearSelection2(True)
  if not get_com_member(c,'IsFixed'):
   assert c.Select4(False,create_empty_dispatch_variant(),False)
   get_com_member(model,'FixComponent')
   assert get_com_member(c,'IsFixed')
  model.ClearSelection2(True)
 model.ForceRebuild3(False)
 print('Components',len(get_components(model)))
 check=get_interference_detection(model)
 (root/'interference.json').write_text(json.dumps(check,ensure_ascii=False,default=str,indent=2),encoding='utf8')
 print(str(check)[:650])
 finish('Libra_R1',None,False)
for k in (sys.argv[1:] if __name__=="__main__" else []):globals()[k]()



