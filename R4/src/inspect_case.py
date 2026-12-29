from preview import *
from shapely.geometry import Point,LineString
sheet=Image.new('RGB',(1420,1410),'#f4f8fa')
for i,(key,zoom) in enumerate([('01_Frame',1),('02_Cover_R3',1),('02_Cover_R4_M3',1),('03_Button',5)]):
 for j,(az,el) in enumerate([(-30,42),(0,90),(0,0),(90,0)]):
  sheet.paste(render(key,az,el,340,zoom),(5+j*354,5+i*350))
sheet.save('Verification/mesh_views.png')
# Center area as seen through display face. All geometry comes from exported PCB, no fill caches.
paths=json.loads(Path('Verification/board.json').read_text())['bottom_paths_mm']
colors={'NRST':'#ec9a53','KEY':'#9d87ed','SWDIO':'#57b7ff','SWCLK':'#5bdfba'}
img=Image.new('RGB',(1360,940),'#0a2035')
pen=ImageDraw.Draw(img)
def p(x,y):return round(455+42*x),round(466-42*y)
for i in range(-10,11):
 pen.line((p(i,-10),p(i,10)),fill='#153149',width=1)
 pen.line((p(-10,i),p(10,i)),fill='#153149',width=1)
for r,color,border in [(4.1,'#0f2a42','#8fadbd'),(1.7,'#eef2f3','#c6cdd4')]:
 pen.ellipse([p(-r,r),p(r,-r)],fill=color,outline=border,width=3)
def pt(x,y):return p(.0254*x,.0254*y)
for l in Path('PCB/Libra_R4.epcb').read_text(encoding='utf8').splitlines():
 if not l.startswith(('{"type":"VIA"','{"type":"LINE"')) or l.endswith('|||'):continue
 h,b=l[:-1].split('||',1);e=json.loads(b)
 if 'centerX' in e:
  x,y=pt(e['centerX'],e['centerY'])
  if 20<x<885:pen.ellipse((x-12,y-12,x+12,y+12),outline='#c2b793',width=5)
 elif e.get('layerId')==2:
  pen.line((pt(e['startX'],e['startY']),pt(e['endX'],e['endY'])),fill=colors.get(e['netName'],'#48627a'),width=round(e['width']*.0254*42))
pen.rectangle((891,0,1360,940),fill='#0a2035')
label(pen,403,443,'Ø3.4',39,'#0c314c',True)
label(pen,929,106,'R4    /    板心',38,'white',True)
label(pen,929,192,'从表盘正面透视底层',25,'#a8c3d5')
label(pen,929,238,'每格 1 mm，未显示铺铜',25,'#a8c3d5')
for i,(net,c) in enumerate(colors.items()):
 y=350+70*i
 pen.line((930,y,996,y),fill=c,width=8)
 label(pen,1020,y-21,net,30,c,True)
label(pen,929,674,'中心非金属化通孔 Ø3.4',25,'#f0f8ff')
label(pen,929,728,'虚拟圆圈标出覆铜避让边界',24,'#a8c3d5')
label(pen,929,772,'半径 4.1 mm',24,'#a8c3d5')
img.save('PCB/板心走线.png')
