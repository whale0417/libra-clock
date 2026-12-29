from seed import *
for k in sys.argv[1:]:
 u=P if k=='pcb' else S
 switch(u)
 src=pathlib.Path('PCB/Libra.'+('epcb' if u==P else 'esch')).read_text(encoding='utf8')
 old=source(u)
 print(k,old.count('"type":"COMPONENT"'),flush=True)
 assert old.count('"type":"COMPONENT"') in (18,19,167,168)
 print(run(guard(u)+'return await eda.sys_FileManager.setDocumentSource('+json.dumps(src)+')'),flush=True)
 time.sleep(2)
 now=source(u);f(k+'.readback').write_text(now,encoding='utf8')
 print(len(now),now.count('"type":"COMPONENT"'),run(guard(u)+('return await eda.pcb_Document.zoomToBoardOutline()' if u==P else 'return await eda.dmt_EditorControl.zoomToAllPrimitives()')))
