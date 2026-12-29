"""Exercise the linked reset loop with synthetic register reads. WFI advances to a test event."""
from check_fw import *
from unicorn import UC_HOOK_MEM_READ
import re
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
for a,n in [(base,65536),(0x20000000,8192),(0x50000000,8192),(0x40000000,0x30000),(0xe000e000,0x2000)]:u.mem_map(a,n)
u.mem_write(base,raw)
u.reg_write(UC_ARM_REG_SP,v[0])
def put(a,x):u.mem_write(a,struct.pack('<I',x))
def get(a):return int.from_bytes(u.mem_read(a,4),'little')
def ready(u,access,a,size,val,arg):
 put(a,get(a)|(0x28 if a==0x40002804 else 2))
for a in (0x40002804,0x4002105c):u.hook_add(UC_HOOK_MEM_READ,ready,begin=a,end=a+3)
disasm=subprocess.check_output(['arm-none-eabi-objdump','-d',fw/'libra.elf']).decode(errors='replace')
idle,stop=[int(m,16) for m in re.findall(r'([0-9a-f]+):\s+bf30\s+wfi',disasm)]
def run(start):
 u.emu_start(start+1,base,count=10000)
 pc=u.reg_read(UC_ARM_REG_PC)
 assert pc in (idle+2,stop+2),hex(pc)
 return pc
key=0x50000010
put(key,256)
pc=run(sym['reset'])
assert pc==idle+2 and get(0xe000e014)==1999
def advance(delta,held=False,rtc=0):
 global pc
 put(sym['tick'],get(sym['tick'])+delta)
 put(key,0 if held else 256);put(0x4000281c,rtc)
 pc=run(pc)
def keypress(length=80):
 for i in range(25):advance(1,True)
 advance(length-25,True)
 for i in range(25):advance(1)
def hands():return list(u.mem_read(sym['hands'],3))
advance(9999,rtc=9)
assert pc==idle+2 and hands()[0]==mapped(10)
advance(1,rtc=10)
assert pc==stop+2 and get(0xe000e010)==0 and get(0xe000ed10)&4
for row in read('rows',12):assert get(0x50000000+(row>>4)*1024)>>(2*(row&15))&3==3
advance(0,True,rtc=45)
assert get(0xe000e010)==7 and not get(0xe000ed10)&4
advance(1,False,rtc=45);assert hands()[0]==mapped(46)
keypress();keypress()
advance(12000)
assert pc==idle+2
keypress();keypress()
advance(10000)
assert pc==stop+2
advance(0,True)
keypress(1600); assert hands()[0]==255
keypress();keypress(1600);assert hands()[2]==mapped(122)
keypress();keypress(1600);advance(1)
assert hands()==[mapped(1),mapped(62),mapped(122)],hands()
print('PASS simulated boot reload, 10 s timeout, blank rows, wake/resync, double tap, edit 01:01:00')
with (root/'Verification/firmware.txt').open('a',encoding='utf8') as f:f.write('Mocked registers PASS: boot reload, timeout, blank rows at STOP, wake, double tap and setting 01:01:00.\n')

