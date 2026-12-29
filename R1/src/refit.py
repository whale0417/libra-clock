import mech as m
from sw_connect import *
from sw_assembly import get_components
sw=m.sw
a=get_com_member(sw,"ActiveDoc")
assert get_com_member(a,'GetPathName')==str(m.root/'Libra_R1.SLDASM')
print(get_components(a))
sw.CloseDoc('Libra_R1.SLDASM')
for p in sorted(m.root.glob('0?_*.SLDPRT')):
 obj=open_document(sw,str(p),raise_on_error=True)
 assert obj is not None
m.assemble()
print(get_components(m.model))
