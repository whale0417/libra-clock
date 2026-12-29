from seed import *
d=run(guard(P)+'return await eda.pcb_Drc.check(true,false,true)')
f('drc.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
for g in d:
 print(g['name'],g['count'])
 for t in g['list']:
  print(t['name'],t['count'])
  for b in t['list'][:4]:
   print([round(x*.0254,2) for x in b.get('pos',{}).values()],b.get('obj1'),b.get('obj2'),b['explanation']['str'])
