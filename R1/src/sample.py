from seed import *
switch(P)
dev={a:cat['C965804'][a] for a in ['uuid','libraryUuid']}
print(run(guard(P)+"""let a=await eda.pcb_PrimitiveComponent.create("""+json.dumps(dev)+""",1,0,800,90);let b=await a.getAllPins();await eda.pcb_PrimitiveArc.create('',11,100,200,100,0,180,4);await eda.pcb_PrimitiveString.create(3,100,300,'LIBRA','default',55,6,5,0,false,0,false,false);return b.map(p=>[p.getState_X(),p.getState_Y(),p.getState_PadNumber()])"""))
s=source(P);f('pcb.test').write_text(s,encoding='utf8')
for l in s.splitlines():
 if '"type":"ARC"' in l or 'LIBRA' in l or '"y":800,' in l:print(l[:650])
