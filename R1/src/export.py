from seed import *
import zipfile,io
methods={'Libra_R1.epro2':"sys_FileManager.getProjectFile('Libra_R1',undefined,'epro2')",'Gerber_R1.zip':"pcb_ManufactureData.getGerberFile('Gerber_R1')",'Placement.csv':"pcb_ManufactureData.getPickAndPlaceFile('Libra','csv')",'PCB.pdf':"pcb_ManufactureData.getPdfFile('Libra')"}
for k in sys.argv[1:]:
 try:
  data=run(guard(P)+"let b=await eda."+methods[k]+";if(!b)return null;let t=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<t.length;i+=16384){s+=String.fromCharCode(...t.slice(i,i+16384))}return [b.name,b.size,btoa(s)]")
  import base64
  raw=base64.b64decode(data[2]);assert len(raw)==data[1];print(k,data[0],len(raw),raw[:14],flush=True)
  if raw[:2]==b'PK':
   with zipfile.ZipFile(io.BytesIO(raw)) as z:print(z.testzip(),z.namelist()[:8])
  pathlib.Path('PCB',k).write_bytes(raw)
 except Exception as e:print(str(e)[:220],flush=True)

