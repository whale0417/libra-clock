from build import *
for k,u in [('sch',S),('pcb',P)]:
 switch(u)
 print(k,run(guard(u)+'return await eda.'+k+'_Document.save()'))
 nl=json.loads(run(guard(u)+'return await eda.'+k+'_Net'+('list' if k=='sch' else '')+'.getNetlist()'))
 f(k+'.net').write_text(json.dumps(nl,ensure_ascii=False),encoding='utf8')
 cs=nl['components'];errors=[];designators=set()
 for key,c in cs.items():
  ref=c['props'].get('Designator','');designators.add(ref)
  if ref not in parts:errors.append(ref);continue
  for i,n in enumerate(parts[ref][-1]):
   actual=c['pinInfoMap'].get(str(i+1),{}).get('net')
   if n!=actual:errors.append([ref,i+1,n,actual])
 print(len(cs),len(errors),errors[:8],len(set(parts)-designators))
 print([(a,b['props'].get('Unique ID'),b['props'].get('Designator')) for a,b in cs.items()][:2])
 f(k+'.final').write_text(source(u),encoding='utf8')
 if k=='sch':
  d=run(guard(u)+'return await eda.sch_Drc.check(true,false,true)');f('erc.json').write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');print(str(d)[:260])

