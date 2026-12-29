from layout import *
import zipfile,re,collections
z=zipfile.ZipFile('PCB/Gerber_R1.zip')
def silkprint():
 s=z.read('Gerber_TopSilkscreenLayer.GTO').decode()
 defs={i:d for i,d in re.findall(r'%ADD(\d+)C,([\d.]+)',s)}
 svg=[];fill=False;path=''
 def flush():
  if path:
   a='fill="#e9edf4" fill-rule="evenodd"' if fill else f'fill="none" stroke="#e9edf4" stroke-width="{width}"'
   svg.append(f'<path {a} d="{path}"/>')
 for l in s.splitlines():
  if l.startswith('G54'):
   flush();path='';width=defs[l[4:-1]]
  if l.startswith('G36') or l.startswith('G37'):
   flush();path='';fill=l.startswith('G36')
  m=re.match(r'G0([123])X(-?\d+)Y(-?\d+)(?:I(-?\d+)J(-?\d+))?D0([12])',l)
  if m:
   a,x,y,i,j,k=m.groups();x=int(x)/1e5;y=-int(y)/1e5
   if a=='1':path+=('M' if k=='2' else 'L')+f'{x} {y}'
   else:
    r=hypot(int(i),int(j))/1e5;path+=f'A{r} {r} 0 0 {int(a=="2")} {x} {y}'
 flush();return ''.join(svg)
def proof():
 svg='<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1800" viewBox="-50 -50 100 100" stroke-linejoin="round" stroke-linecap="round"><rect x="-50" y="-50" width="100" height="100" fill="#e4e8ec"/><circle r="48" fill="#0d2039" stroke="#807156" stroke-width=".14"/>'
 for n,l,x,y,X,Y,w in tracks:
  if l==1:svg+=f'<path d="M{x} {-y} L{X} {-Y}" stroke="#152943" stroke-width="{w}"/>'
 for _,x,y in vias:svg+=f'<circle cx="{x}" cy="{-y}" r=".15" fill="#080f18"/>'
 for r,a,b,w in gold:
  x,y=pos(r,a);xx,yy=pos(r,b);svg+=f'<path d="M{x} {-y} A{r} {r} 0 0 1 {xx} {-yy}" stroke-width="{w}" fill="none" stroke="#ddb469"/>'
 for n,l,x,y,w,h,a,ref,num in pads:
  if not l:svg+=f'<rect x="{x-w/2}" y="{-y-h/2}" width="{w}" height="{h}" transform="rotate({-a} {x} {-y})" fill="#d3ad6e"/>'
 svg+=silkprint()+'</svg>'
 Path('check/proof.svg').write_text(svg,encoding='utf8')
from grid import routes
tracks,vias=routes();proof()
