from build import *
for k in sys.argv[1:]:
 u=P if k=='pcb' else S;switch(u);q='pcb' if u==P else 'sch'
 old=source(u)
 cur=parse(old); init(k);from build import data,seeddata
 ids={h.get('id') for h,v in seeddata}-{h.get('id') for h,v in data}
 if u==P:ids.update(['ada04c1b78b91bbc','4b91435a2cbb0187'])
 print(k,len(old),collections.Counter(h['type'] for h,v in cur if h.get('id') in ids))
 for t in (['Component','Line','Via','String'] if u==P else ['Component','Wire']):
  rm=[h.get('id') for h,v in cur if h.get('id') in ids and h['type']==t.upper()]
  if rm:print(t,len(rm),run(guard(u)+'return await eda.'+q+'_Primitive'+t+'.delete('+enc(rm)+')'))
 print(run(guard(u)+'return await eda.'+q+'_Document.save()'))


