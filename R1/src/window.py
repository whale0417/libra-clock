import mech as m
from sw_connect import *
from sw_review import activate_model_for_preview,save_preview
from pathlib import Path
import json
sw=m.sw
root=m.root
def active(name):
 obj=open_document(sw,str(root/name),raise_on_error=True)
 assert activate_model_for_preview(obj)
 assert Path(get_com_member(obj,'GetPathName'))==root/name
 return obj
asm=active('Libra_R1.SLDASM')
assert save_document(asm)
sw.CloseDoc('Libra_R1.SLDASM')
for p in root.glob('0?_*.SLDPRT'):
 if p.name in snapshot_open_documents(sw):sw.CloseDoc(p.name)
m.back()
m.model=active('04_PCB_REF.SLDPRT')
pad=m.feature('SWD 2.54mm x 5',lambda:[m.rect(17-2.54*i,14.8,2,1.25) for i in range(5)],3.2,3.24)
m.set_feature_appearance(pad,'#f5c566')
m.finish('04_PCB_REF','#13336a',False)
m.model=active('Libra_R1.SLDASM')
m.model.ForceRebuild3(False)
assert len(m.get_components(m.model))==6
check=m.get_interference_detection(m.model)
print(check,flush=True)
assert check['status']=='pass' and check['interference_count']==0
(root/'interference.json').write_text(json.dumps(check,indent=2,default=str),encoding='utf8')
m.finish('Libra_R1',None,False)
