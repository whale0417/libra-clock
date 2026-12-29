from bridge import *
P='784a1d7cc1a56bea';S='dbe44d4fa62d2d85'
def guard(u):return "if((await eda.dmt_SelectControl.getCurrentDocumentInfo())?.uuid!=='"+u+"')throw Error('Document changed');"
def switch(u):
 run("if((await eda.dmt_Project.getCurrentProjectInfo()).uuid!=='c0f770c69c8a44f984d088bb9d7b50c0')throw Error('wrong project');return await eda.dmt_EditorControl.openDocument('"+u+"')")
 time.sleep(1.3);run(guard(u)+'return true')
def source(u):return run(guard(u)+'return await eda.sys_FileManager.getDocumentSource()')
parts='C3018720 C236802 C965804 C965807 C965801 C21190 C22975 C25804 C14663 C19702 C16780 C1647 C1986212 C8598 C2826648 C26638 C172771 C15127'.split()
cat=json.load(open('check/catalog.json',encoding='utf8'))
def f(t):return pathlib.Path('check',t)
def seed(u,k):
 switch(u)
 if not f(k+'.orig').exists():f(k+'.orig').write_text(source(u),encoding='utf8')
 orig=f(k+'.orig').read_text(encoding='utf8')
 if orig.count('"type":"COMPONENT"')>int(u==S):raise ValueError('nonempty')
 info={}
 for i,c in enumerate(parts):
  dev=json.dumps({a:cat[c][a] for a in ['libraryUuid','uuid']})
  x,y=(i%5*800, -(i//5)*800) if k=='pcb' else (140+i%5*195,-160-i//5*160)
  if k=='pcb':
   code=f"let a=await eda.pcb_PrimitiveComponent.create({dev},{1 if i in (2,3,4) else 2},{x},{y},0);"
   calls=['PadNumber','X','Y','Rotation','Pad','PrimitiveId']
  else:
   code=f"let a=await eda.sch_PrimitiveComponent.create({dev},{x},{y});"
   calls=['PinNumber','X','Y','Rotation','PinName','PrimitiveId']
  code+="if(!a)return null; let b=await a.getAllPins();return [a.getState_PrimitiveId(),b.map(v=>["+",".join("v.getState_"+j+"()" for j in calls)+"])]"
  result=run(guard(u)+code)
  info[c]=[x,y,result]
  print(c,str(result)[:160],flush=True)
  f(k+'.pins').write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
 if k=='pcb':
  run(guard(u)+"await eda.pcb_PrimitiveLine.create('GND',1,0,400,300,400,8);await eda.pcb_PrimitiveVia.create('GND',300,400,12,24);return true")
 else:run(guard(u)+"await eda.sch_PrimitiveWire.create([100,-60,135,-60],'GND');return true")
 f(k+'.seed').write_text(source(u),encoding='utf8')
if __name__=='__main__':
 for k in sys.argv[1:]:seed(P if k=='pcb' else S,k)
