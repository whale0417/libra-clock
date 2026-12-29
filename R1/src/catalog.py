from bridge import *
r=run("return await eda.lib_Device.getByLcscIds("+json.dumps(sys.argv[1:])+")")
d={p['otherProperty']['Supplier Part']:p for p in r}
f=pathlib.Path('check/catalog.json')
if f.exists(): d={**json.loads(f.read_text(encoding='utf8')),**d}
f.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
for c,p in d.items():print(c,p['name'],p['otherProperty'].get('Supplier Footprint'),p['description'][:65])

