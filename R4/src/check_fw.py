from pathlib import Path
import subprocess,struct,csv
from intelhex import IntelHex
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS
from unicorn.arm_const import *
root=Path(__file__).resolve().parents[1]
fw=root/'FW'
raw=(fw/'libra.bin').read_bytes()
assert IntelHex(str(fw/'libra.hex')).tobinstr()==raw
sym={f[2]:int(f[0],16) for l in subprocess.check_output(['arm-none-eabi-nm',fw/'libra.elf']).decode().splitlines() if len(f:=l.split())==3}
v=struct.unpack('<48I',raw[:192])
assert v[0]==0x20002000 and all(v[i]==sym[f]+1 for i,f in [(1,'reset'),(2,'fault'),(3,'fault'),(15,'timer'),(23,'wake')])
uc=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
base=0x08000000
for a,n in [(base,65536),(0x20000000,8192),(0x50000000,8192)]:uc.mem_map(a,n)
uc.mem_write(base,raw)
uc.reg_write(UC_ARM_REG_SP,v[0])
def call(f,*args):
 for reg,x in zip((UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2),args):uc.reg_write(reg,x)
 uc.reg_write(UC_ARM_REG_LR,base+1)
 uc.emu_start(sym[f]+1,base,count=4096)
 assert uc.reg_read(UC_ARM_REG_PC)==base
nets=list(csv.reader((root/'PCB/Nets.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
pin={s:n for n,io,count,pins in nets for s in pins.split(', ')}
io={n:16*(ord(i[1])-65)+int(i[2:]) for n,i,*_ in nets if i.startswith('P')}
def mapped(led):
 row=int(pin['LED%d.1'%led][1:])
 col=pin['LED%d.2'%led]
 return row*16+(10 if col=='H' else int(col[1])+(5 if col[0]=='M' else 0))
def read(s,n):return bytes(uc.mem_read(sym[s],n))
assert list(read('rows',12))==[io['K%02d'%i] for i in range(12)]
assert list(read('cols',11))==[io['DS%d'%i] for i in range(5)]+[io['DM%d'%i] for i in range(5)]+[io['DH']]
for t in range(43200):
 call('display',t,0,345)
 assert list(read('hands',3))==[mapped(t%60+1),mapped(t//60%60+61),mapped(t//3600+121)]
for e in (1,2):
 for ms in (0,249,250,499,500):
  call('display',0,e,ms)
  assert list(read('hands',3))==[255,255 if e==2 and ms%500>=250 else 2+5,255 if e==1 and ms%500>=250 else 10]
sc=read('schedule',40)
assert [sc.count(i) for i in range(15)]==[3,1,1,2,1,1,2,1,1,2,1,1,7,8,8]
uc.mem_write(sym['previous'],b'\xff')
for sec in range(60):
 call('display',sec,0,0)
 for k in sc:
  call('timer')
  assert read('previous',1)[0]==(mapped(k*5+1) if k<12 else read('hands',3)[k-12])
assert int.from_bytes(read('tick',4),'little')==600
out=f'ARM emulation PASS • {len(raw)} bytes HEX/BIN + vectors\n43200 s x 3 hands vs R3 netlist, 23 GPIO and 12 reference positions\n2400 scan slots (including coincidences), 600 ms ticks, hour/minute edit blink boundaries\nNo physical oscillator, power, key, STOP/wake or optical test.\n'
print(out)
(root/'Verification/firmware.txt').write_text(out,encoding='utf8')
