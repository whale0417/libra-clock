const fs=require('fs')
const {Resvg}=require(process.env.TEMP+'/libra_clock_concept_1221/node_modules/@resvg/resvg-js')
const G='#f0c474',W='#eff5ff',M='#a5bdd3'
function T(x,y,s,z=24,c=W,a='start',b=400){return '<text x="'+x+'" y="'+y+'" font-size="'+z+'" fill="'+c+'" font-weight="'+b+'" text-anchor="'+a+'" font-family="Microsoft YaHei">'+s+'</text>'}
function P(d,c='none',stroke='none',w=2){return '<path d="'+d+'" fill="'+c+'" stroke="'+stroke+'" stroke-width="'+w+'"/>'}
function C(x,y,r,c,l='none',w=1){return '<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'" stroke="'+l+'" stroke-width="'+w+'"/>'}
let s='<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="810" viewBox="0 0 1500 810"><rect width="1500" height="810" fill="#0b1423"/>'
s+=T(66,87,'星轨钟   /   SWD 烧录接口',40,W,'start',700)+T(1430,83,'LIBRA    R1',24,G,'end',600)+P('M65 123H1430','none','#32465e')
s+=T(305,201,'后盖朝向你，按键在下',25,W,'middle',600)+C(305,460,218,'#364457','#698198',3)+C(305,460,208,'#253347','#152135',3)+C(305,580,17,'#0f1725')+C(305,580,12.5,G)
s+=P('M321.8 386H390.3L397.6 396.6L390.3 407.3H321.8Z','#0d1625',G,1.8)
for(let i=0;i<5;i++)s+=P('M'+(330+i*10.88)+' 394h8.55v5.35h-8.55Z',G)
s+=P('M399 386L563 266H600M399 407L563 490H600','none','#627991',1.6)
s+=T(1005,201,'从左向右接线   ·   间距 2.54 mm',26,W,'middle',600)
s+=P('M616 265H1336L1412.5 377.5L1336 490H616Z','#243750','#72849a',3)
for(let [i,p] of ['GND','NRST','SWCLK','SWDIO','VREF'].entries()){
 let x=747.4+i*114.3
 s+=T(x,323,'TP'+(5-i),21,i===4?G:M,'middle',600)+P('M'+(x-45)+' 349.4h90v56.2h-90Z',G)+T(x,451,p,21,W,'middle',600)
}
s+=T(618,556,'尖端指向 TP1，连接下载器的目标电压参考端。',24,G)+T(618,603,'用电池供电时，不接下载器的电源输出。',24,W)+T(618,650,'焊盘距后盖外表面约 17.2 mm，需使用长探针。',24,W)
s+=P('M65 711H1430','none','#32465e')+T(65,765,'芯片   PY32F030K28T6',22,M)+T(580,765,'SWDIO   PA13      /      SWCLK   PA14      /      NRST   PF2',21,M)+T(1430,765,'VREF   3.6 V',21,M,'end')
s+='</svg>'
for(let [file,w] of [['SWD.png',1800],['../check/swd-small.png',900]])fs.writeFileSync('FW/'+file,new Resvg(s,{fitTo:{mode:'width',value:w},font:{fontFiles:['C:/Windows/Fonts/msyh.ttc','C:/Windows/Fonts/msyhbd.ttc'],loadSystemFonts:false}}).render().asPng())
