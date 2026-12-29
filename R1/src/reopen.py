from sw_connect import *
from sw_assembly import get_interference_detection,get_components
from sw_review import set_standard_view
from pathlib import Path
import json
sw,m=connect_solidworks(2025)
folder=Path('CAD').resolve()
path=folder/'Libra_R1.SLDASM'
assert Path(get_com_member(m,'GetPathName'))==path
assert save_document(m)
sw.CloseDoc(path.name)
for p in folder.glob('0?_*.SLDPRT'):
 if p.name in snapshot_open_documents(sw):sw.CloseDoc(p.name)
m=open_document(sw,str(path),raise_on_error=True)
assert m is not None
m.ForceRebuild3(False)
comps=get_components(m)
assert len(comps)==6 and all(not c['suppressed'] and Path(c['path']).exists() for c in comps)
for c in get_com_member(m,'GetComponents',True):
 print(get_com_member(c,'Name2'),get_com_member(c,'IsFixed'))
 assert get_com_member(c,'IsFixed')
r=get_interference_detection(m)
print(r)
assert r['status']=='pass' and r['interference_count']==0
(folder/'interference.json').write_text(json.dumps(r,indent=2),encoding='utf8')
set_standard_view(m,'back');m.ViewZoomtofit2()
assert save_document(m)

