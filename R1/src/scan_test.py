from pathlib import Path
import json,re
fw=Path('FW/libra.c').read_text(encoding='utf-8-sig')
nl=json.loads(Path('check/sch.net').read_text(encoding='utf8'))['components']
comp={v['props']['Designator']:v['pinInfoMap'] for v in nl.values()}
io={v['net']:re.search(r'P[ABF]\d+',v['name'])[0] for v in comp['U1'].values() if re.search(r'P[ABF]\d+',v['name'])}
res={}
for i in range(1,12):
 nets={p['net'] for p in comp[f'R{i}'].values()}
 src,=nets&set(io)
 net,=nets-{src}
 res[net]=io[src]
def gpio(s):return s[:2]+'('+s[2:]+')'
table=','.join('{'+gpio(io[comp['LED'+str(i)]['1']['net']])+','+gpio(res[comp['LED'+str(i)]['2']['net']])+'}' for i in range(1,133))
c=fw[:fw.index('static void mode')]+"""
#include <stdio.h>
static unsigned activeK,activeA;
static void mode(unsigned p,unsigned m){if(m==1)activeK=p;}
static void level(unsigned p,int v){if(v)activeA=p;}
"""+fw[fw.index('static void scan'):fw.index('static unsigned seconds')]+"""
const int leds[132][2]={"""+table+"""};
int main(void){
 for(unsigned t=0;t<43200;t++){
  unsigned indices[]={t%60,60+(t/60)%60,120+t/3600};
  for(int i=0;i<3;i++){
   activeA=activeK=0xFFFF;scan(i,t);
   if(leds[indices[i]][0]!=activeK||leds[indices[i]][1]!=activeA)return 1;
  }
 }
 puts("PASS: 129600 GPIO selections vs exported schematic");
 return 0;
}
"""
Path('check/test.c').write_text(c,encoding='utf8')
