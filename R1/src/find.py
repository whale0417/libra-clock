from bridge import *
for q in sys.argv[1:]:
 try:
  r=run("return (await eda.lib_Device.search("+json.dumps(q)+")).slice(0,12)")
  pathlib.Path('check',q+'.json').write_text(json.dumps(r,ensure_ascii=False),encoding='utf8')
  print(q,[(p['name'],p.get('supplierId'),p.get('footprintName')) for p in r[:4]],flush=True)
 except Exception as ex:print(ex)

