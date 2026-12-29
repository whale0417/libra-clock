/* Libra R3 preflight LPR trial, PY32F030K28T6. Clock default HSI 8 MHz, LSE 32768 Hz. */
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
#define PWR_CR1 REG(0x40007000u)
static volatile unsigned tick;
void timer(void){tick++;}
void wake(void){EXTI(12)=BIT(8);}
static int pressed(void){return !(GPIO(KEY,16)&BIT(8));}
static void systick_start(void){
 REG(0xe000e014u)=7999;
 REG(0xe000e018u)=0;
 SYST=7;
}
/* Clocked by HSI, independent of LSE. Called only with interrupts enabled. */
static int wait_bits(volatile uint32_t *reg,uint32_t mask,unsigned limit){
 unsigned start=tick;
 do{
  if((*reg&mask)==mask)return 1;
  __asm volatile("wfi");
 }while((unsigned)(tick-start)<limit);
 return (*reg&mask)==mask;
}
static int sync_rtc(void){
 RTC(4)&=~BIT(3);
 return wait_bits(&RTC(4),BIT(3),250);
}
static int rtc_start(void){
 RCC(0x3c)|=BIT(28)|BIT(10);(void)RCC(0x3c);
 PWR_CR1|=BIT(8);
 if(!wait_bits(&PWR_CR1,BIT(8),100))return 0;
 RCC(0x10)=(RCC(0x10)&~(3u<<16))|(2u<<16);
 RCC(0x5c)|=BIT(0);
 if(!wait_bits(&RCC(0x5c),BIT(1),10000))return 0;
 RCC(0x5c)|=BIT(8)|BIT(15);
 if((RCC(0x5c)&(3u<<8))!=BIT(8))return 0;
 if(!sync_rtc()||!wait_bits(&RTC(4),BIT(5),250))return 0;
 RTC(4)|=BIT(4);
 RTC(8)=0;RTC(12)=32767;
 RTC(4)&=~BIT(4);
 return wait_bits(&RTC(4),BIT(5),250);
}
/* STOP only: select low-power regulator at 1.2 V. Preserve wake timings.
   Restore the original regulator settings before normal sleep. */
static void deep_idle(void){
 blank();
 __asm volatile("cpsid i":::"memory");
 SYST=0;
 EXTI(12)=BIT(8);
 REG(0xe000e280u)=BIT(7);
 REG(0xe000ed04u)=BIT(25);
 uint32_t old=PWR_CR1;
 PWR_CR1=(old&~BIT(9))|BIT(14)|(7u<<16);
 (void)PWR_CR1;
 REG(0xe000ed10u)|=BIT(2);
 if(!pressed())__asm volatile("dsb\nwfi\nisb":::"memory");
 REG(0xe000ed10u)&=~BIT(2);
 PWR_CR1=old;
 systick_start();
 __asm volatile("cpsie i":::"memory");
}
static void delay_ms(unsigned ms){
 unsigned start=tick;
 while((unsigned)(tick-start)<ms)__asm volatile("wfi");
}
/* Do not leave an amber LED and a busy loop powered indefinitely. */
static void clock_error(void){
 for(unsigned j=0;j<6;j++){
  blank();scan(2,(j&1)?21600:0);delay_ms(80);
  blank();delay_ms(250);
 }
 while(pressed())delay_ms(25);
 deep_idle();
}
void reset(void){
 tick=0;
 RCC(0x34)|=0x23;RCC(0x40)|=1;(void)RCC(0x34);
 for(unsigned i=0;i<12;i++){level(rows[i],0);mode(rows[i],3);}
 for(unsigned i=0;i<11;i++){level(cols[i],0);mode(cols[i],1);}
 mode(KEY,0);GPIO(KEY,12)=(GPIO(KEY,12)&~(3u<<16))|BIT(16);
 mode(PA(9),3);mode(PA(10),3);
 EXTI(0x68)&=~255u; EXTI(4)|=BIT(8);EXTI(0x80)|=BIT(8);
 EXTI(12)=BIT(8);REG(0xe000e100u)=BIT(7);
 systick_start();
 while(!rtc_start())clock_error();
 unsigned offset=0,until=0,phase=0,edit=0,set=0,down=0,deb=0,hits=0,last=0,lit=0,always=0,prev=0;
 lit=tick;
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
  if(!edit&&!always&&!deb&&!down&&ms-lit>=10000){deep_idle();
   if(!sync_rtc()){do{clock_error();}while(!rtc_start());}
   lit=tick;continue;}
  blank();
  if(!edit|| (phase!=0&&(phase!=3-edit||ms%500<250)))scan(phase,edit?set:t);
  phase=(phase+1)%3;
 }
}
void fault(void){for(;;){}}
typedef void (*isr)(void);
__attribute__((section(".vectors"),used)) const isr vectors[48]={
 [0]=(isr)0x20002000,[1]=reset,[2]=fault,[3]=fault,[15]=timer,[23]=wake
};
