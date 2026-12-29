/* Libra R4 (R3 matrix compatible), PY32F030K28T6. Clock default HSI 8 MHz, LSE 32768 Hz. */
#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define RCC(a) REG(0x40021000u+(a))
#define RTC(a) REG(0x40002800u+(a))
#define EXTI(a) REG(0x40021800u+(a))
#define SYST REG(0xe000e010u)
#define BIT(i) (1u<<(i))
#define PA(i) (i)
#define PB(i) (16+(i))
#define PF(i) (80+(i))
#define GPIO(p,off) REG(0x50000000u+(((unsigned)(p)>>4)*1024u)+(off))
#define KEY PA(8)
static const uint8_t rows[]={PF(1),PF(3),PA(0),PA(1),PA(2),PB(0),PB(1),PB(2),PA(11),PA(12),PB(8),PF(0)};
static const uint8_t cols[]={PA(3),PA(4),PA(5),PA(6),PA(7),PB(7),PB(6),PB(5),PB(4),PB(3),PA(15)};
static void mode(unsigned p,unsigned m){
 unsigned s=2*(p&15); GPIO(p,0)=(GPIO(p,0)&~(3u<<s))|(m<<s);
}
static void level(unsigned p,int val){GPIO(p,24)=BIT((p&15)+(val?0:16));}
static void blank(void){
 for(unsigned i=0;i<11;i++)level(cols[i],0);
 for(unsigned i=0;i<12;i++)mode(rows[i],3);
}
static void scan(unsigned slot,unsigned t){
 static const unsigned divs[]={1,60,3600};
 unsigned i=(t/divs[slot])%(slot==2?12:60);
 unsigned row=slot==2?i:(i+2)/5%12;
 unsigned col=slot==2?10:(slot*5+(i+2)%5);
 mode(rows[row],1); level(cols[col],1);
}
static unsigned seconds(void){
 unsigned a,b;
 do{a=RTC(24);b=RTC(28);}while(RTC(24)!=a);
 return (a<<16)|(b&65535u);
}
static void sync_rtc(void){RTC(4)&=~8u;while(!(RTC(4)&8u)){}}
static void rtc_start(void){
 RCC(0x3c)|=BIT(28)|BIT(10); (void)RCC(0x3c);
 REG(0x40007000u)|=BIT(8);
 while(!(REG(0x40007000u)&BIT(8))){}
 RCC(0x10)=(RCC(0x10)&~(3u<<16))|(2u<<16);
 RCC(0x5c)|=1u;
 unsigned timeout=12000000;
 while(!(RCC(0x5c)&2u)){
  if(!--timeout){ /* alternating amber 12/6 means LSE startup fault */
   for(unsigned j=0;;j++){
    blank();scan(2,(j&1)?21600:0);
    for(volatile unsigned d=0;d<200000;d++){}
   }
  }
 }
 RCC(0x5c)|=BIT(8)|BIT(15);
 sync_rtc();
 while(!(RTC(4)&32)){}
 RTC(4)|=16;
 RTC(8)=0;RTC(12)=32767;
 RTC(4)&=~16u;
 while(!(RTC(4)&32)){}
}
static int pressed(void){return !(GPIO(KEY,16)&BIT(8));}
static volatile unsigned tick;
/* 4 kHz SysTick. 40 slots per 10 ms frame. 0..11 select S2
   on rows K00..K11. 12..14 select second/minute/hour hands.
   Markers: 12 o'clock x3, other quarters x2, ordinary x1.
   Hands: S x7 (+ marker when aligned), M x8, H x8. */
enum { SEC=12, MINUTE, HOUR, OFF=255 };
static const uint8_t schedule[40]={
 0,MINUTE,1,HOUR,SEC,3,MINUTE,2,HOUR,SEC,
 6,MINUTE,4,HOUR,SEC,0,MINUTE,5,HOUR,9,
 3,MINUTE,7,HOUR,SEC,6,MINUTE,8,HOUR,SEC,
 0,MINUTE,10,HOUR,SEC,9,MINUTE,11,HOUR,SEC
};
static volatile uint8_t hands[3];
static unsigned phase, subms;
static uint8_t previous;
static uint8_t hand(unsigned slot,unsigned i){
 return slot==2 ? (uint8_t)(16*i+10) :
    (uint8_t)(16*((i+2)/5%12)+slot*5+(i+2)%5);
}
static void display(unsigned t,unsigned edit,unsigned ms){
 unsigned blink=ms%500>=250;
 hands[0]=edit ? OFF : hand(0,t%60);
 hands[1]=(edit==2&&blink) ? OFF : hand(1,t/60%60);
 hands[2]=(edit==1&&blink) ? OFF : hand(2,t/3600%12);
}
void timer(void){
 /* Turn off the previous column before disconnecting its row. */
 if(previous!=OFF){
  level(cols[previous&15],0);
  mode(rows[previous>>4],3);
 }
 unsigned k=schedule[phase];
 unsigned addr=k<12 ? k*16+2 : hands[k-SEC];
 previous=(uint8_t)addr;
 if(addr!=OFF){
  mode(rows[addr>>4],1);
  level(cols[addr&15],1);
 }
 if(++phase==40)phase=0;
 if(++subms==4){subms=0;tick++;}
}
void wake(void){EXTI(12)=BIT(8);}
static void deep_idle(void){
 SYST=0;
 __asm volatile("cpsid i":::"memory");
 blank();
 EXTI(12)=BIT(8);
 REG(0xe000ed04u)=BIT(25);
 REG(0xe000ed10u)|=4;
 if(!pressed())__asm volatile("dsb\nwfi\nisb":::"memory");
 REG(0xe000ed10u)&=~4u;
 __asm volatile("cpsie i":::"memory");
 sync_rtc();REG(0xe000e018)=0;SYST=7;
}
void reset(void){
 tick=phase=subms=0;previous=OFF;
 RCC(0x34)|=0x23;RCC(0x40)|=1;(void)RCC(0x34);
 for(unsigned i=0;i<12;i++){level(rows[i],0);mode(rows[i],3);}
 for(unsigned i=0;i<11;i++){level(cols[i],0);mode(cols[i],1);}
 mode(KEY,0);GPIO(KEY,12)=(GPIO(KEY,12)&~(3u<<16))|BIT(16);
 mode(PA(9),3);mode(PA(10),3);
 EXTI(0x68)&=~255u; EXTI(4)|=BIT(8);EXTI(0x80)|=BIT(8);
 EXTI(12)=BIT(8);REG(0xe000e100u)=BIT(7);
 rtc_start();
 unsigned offset=0,until=0,edit=0,set=0,down=0,deb=0,hits=0,last=0,lit=0,always=0,prev=0;
 display(seconds()%43200u,0,0);
 REG(0xe000e014u)=1999;REG(0xe000e018u)=0;SYST=7;
 for(;;){
  __asm volatile("wfi");
  unsigned ms=tick;if(prev==ms)continue;prev=ms;
  unsigned raw=seconds(),t=(raw+offset)%43200u;
  if(pressed()){if(deb<25)deb++;}else if(deb)deb--;
  if(deb==25&&!down){down=1;until=ms;lit=ms;}
  if(down&&!deb){
   down=0;unsigned dur=ms-until;lit=ms;
   if(dur>=1500){
    hits=0;
    if(!edit){edit=1;set=t-t%60;}
    else if(edit==1)edit=2;
    else {offset=(set+43200u-raw%43200u)%43200u;edit=0;}
   }else if(edit==1)set=(set+3600)%43200;
   else if(edit==2)set=set/3600*3600+(set/60+1)%60*60;
   else if(hits&&ms-last<450){always^=1;hits=0;}
   else{last=ms;hits=1;}
  }
  if(hits&&ms-last>=450)hits=0;
  if(edit&&ms-lit>30000&&!down)edit=0;
  if(!edit&&!always&&!deb&&!down&&ms-lit>=10000){deep_idle();lit=tick;continue;}
  display(edit?set:t,edit,ms);
 }
}
void fault(void){for(;;){}}
typedef void (*isr)(void);
__attribute__((section(".vectors"),used)) const isr vectors[48]={
 [0]=(isr)0x20002000,[1]=reset,[2]=fault,[3]=fault,[15]=timer,[23]=wake
};
