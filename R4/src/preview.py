"""Rasterize the actual print meshes with a depth buffer and draw the firmware slot diagram."""
import os,json,math,struct
from pathlib import Path
import cv2,numpy as np,trimesh
from PIL import Image,ImageDraw,ImageFont
os.chdir(Path(__file__).resolve().parents[1])
def render(name,az=-22,el=56,N=620,zoom=1):
 m=trimesh.load('STL/'+name+'.stl')
 m.vertices-=m.bounds.mean(0)
 N*=2
 a,b=np.radians([az,el])
 right=np.array([np.cos(a),np.sin(a),0])
 view=np.array([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)])
 up=np.cross(view,right)
 v=m.vertices@np.array([right,-up,view]).T*N*zoom/124+[N/2,N/2,0]
 depth=np.full((N,N),-1e4,np.float32)
 lum=np.zeros_like(depth)
 for (p,q,r),norm in zip(v[m.faces],m.face_normals):
  if norm@view<1e-6:continue
  x0,y0=np.maximum(np.floor(np.minimum(np.minimum(p,q),r)[:2]).astype(int),0)
  x1,y1=np.minimum(np.ceil(np.maximum(np.maximum(p,q),r)[:2]).astype(int)+1,N)
  if x0>=x1 or y0>=y1:continue
  dx,dy,dz=q-p
  ex,ey,ez=r-p
  den=dx*ey-dy*ex
  if abs(den)<.00001:continue
  y,x=np.ogrid[y0:y1,x0:x1];x=x-p[0];y=y-p[1]
  u=(x*ey-y*ex)/den;w=(y*dx-x*dy)/den
  z=p[2]+u*dz+w*ez
  s=np.s_[y0:y1,x0:x1]
  mask=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)&(z>depth[s])
  depth[s][mask]=z[mask]
  lum[s][mask]=.40+.46*max(0,norm@np.array([-.52,-.36,.77]))+.16*max(0,norm@view)
 inside=depth>-5000
 origin=np.where(inside,depth,0.)
 for rad in (3,9,26):
  blur=cv2.blur(origin,(rad*2+1,rad*2+1))
  lum-=np.clip((blur-origin)/rad,0,1)*.14
 pix=np.where(inside[...,None],lum[...,None]*[163,203,226]+[6,13,23],[244,248,250])
 return Image.fromarray(np.uint8(np.clip(pix,0,255))).resize((N//2,N//2),Image.Resampling.LANCZOS)
def label(d,x,y,t,size=28,fill='#102e45',bold=False):
 f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if bold else '')+'.ttc',size)
 d.text((x,y),t,font=f,fill=fill)
page=Image.new('RGB',(1520,1140),'#f4f8fa')
d=ImageDraw.Draw(page)
label(d,65,35,'星轨钟   /   R4     螺丝固定结构',44,bold=True)
label(d,65,111,'两种后盖共用前框和按键。图中均为打印方向，后盖内侧朝上。',25)
for i,(key,title,desc) in enumerate([('01_Frame','共用前框','四处热熔螺母孔，取消弹性卡扣'),('02_Cover_R3','A   ·   现有 R3 主板','电池盒横置，周边压圈固定 PCB'),('02_Cover_R4_M3','B   ·   新制 R4 主板','电池盒竖置，中心柱增加一颗 M3 螺丝')]):
 x=15+i*500
 page.paste(render(key,N=492),(x,165))
 label(d,x+33,651,title,30,bold=True)
 label(d,x+33,706,desc,23)
d.line((55,785,1460,785),'#b5c8d3',2)
page.paste(render('00_Insert_Test',az=-12,el=47,N=330,zoom=3.65),(40,795))
page.paste(render('03_Button',az=-15,el=30,N=280,zoom=5),(795,824))
label(d,395,869,'热熔试片',29,bold=True)
label(d,395,930,'从缺口端起依次为',23)
label(d,395,971,'Ø3.8、4.0、4.2 mm',23)
label(d,1100,869,'共用按键',29,bold=True)
label(d,1100,930,'可沿用原 R2 按键',23)
label(d,1100,971,'先确认回弹和空行程',23)
page.save('CAD/结构对照.png')
# Timing diagram programmed into the compiled image.
raw=Path('FW/libra.bin').read_bytes()
from subprocess import check_output
address=next(int(l.split()[0],16) for l in check_output(['arm-none-eabi-nm','FW/libra.elf']).decode().splitlines() if l.endswith(' schedule'))-0x8000000
schedule=raw[address:address+40]
S=2
pix=np.zeros((810*S,1520*S,3),dtype='float32')
for slot in schedule:
 idx,r,c,v=(slot*5,43.5,[.12,1,.57],1) if slot<12 else [(23,43.5,[.12,1,.57],1),(38,37.5,[.18,.59,1],1),(50,29.1,[1,.54,.15],1)][slot-12]
 a=idx*math.pi/30
 x,y=(round(i*S) for i in (400+7.5*r*math.sin(a),405-7.5*r*math.cos(a)))
 yy,xx=np.ogrid[-90:91,-90:91]
 r2=xx**2+yy**2
 glow=(np.exp(-r2/125)*.32+np.exp(-r2/1400)*.025+np.exp(-r2/3400)*.01)
 pix[y-90:y+91,x-90:x+91]+=glow[...,None]*c
im=Image.fromarray(np.uint8(255*np.clip((pix+[.018,.033,.07]),0,1))).resize((1520,810),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im)
label(d,817,136,'星轨钟    /    夜间显示',37,'#c0d0df',True)
label(d,812,210,'10 : 38 : 23',83,'#f3f6ff',True)
for j,(t,c) in enumerate([('橙色内圈     10 时','#ffab57'),('蓝色中圈     38 分','#5bbaff'),('绿色外圈     23 秒','#53eeb1')]):
 label(d,822,392+60*j,t,29,c)
label(d,820,615,'外圈每 5 秒一个刻度，12 点最亮',27,'#a8bbcf')
label(d,820,673,'按扫描时隙绘制，实际亮度以样机为准',22,'#8092ae')
im.save('FW/夜间刻度.png')
