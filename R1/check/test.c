/* Libra R1, PY32F030K28T6. Clock default HSI 8 MHz, LSE 32768 Hz. */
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

#include <stdio.h>
static unsigned activeK,activeA;
static void mode(unsigned p,unsigned m){if(m==1)activeK=p;}
static void level(unsigned p,int v){if(v)activeA=p;}
static void scan(unsigned slot,unsigned t){
 static const unsigned divs[]={1,60,3600};
 unsigned i=(t/divs[slot])%(slot==2?12:60);
 unsigned row=slot==2?i:(i+2)/5%12;
 unsigned col=slot==2?10:(slot*5+(i+2)%5);
 mode(rows[row],1); level(cols[col],1);
}

const int leds[132][2]={{PF(1),PA(5)},{PF(1),PA(6)},{PF(1),PA(7)},{PF(3),PA(3)},{PF(3),PA(4)},{PF(3),PA(5)},{PF(3),PA(6)},{PF(3),PA(7)},{PA(0),PA(3)},{PA(0),PA(4)},{PA(0),PA(5)},{PA(0),PA(6)},{PA(0),PA(7)},{PA(1),PA(3)},{PA(1),PA(4)},{PA(1),PA(5)},{PA(1),PA(6)},{PA(1),PA(7)},{PA(2),PA(3)},{PA(2),PA(4)},{PA(2),PA(5)},{PA(2),PA(6)},{PA(2),PA(7)},{PB(0),PA(3)},{PB(0),PA(4)},{PB(0),PA(5)},{PB(0),PA(6)},{PB(0),PA(7)},{PB(1),PA(3)},{PB(1),PA(4)},{PB(1),PA(5)},{PB(1),PA(6)},{PB(1),PA(7)},{PB(2),PA(3)},{PB(2),PA(4)},{PB(2),PA(5)},{PB(2),PA(6)},{PB(2),PA(7)},{PA(11),PA(3)},{PA(11),PA(4)},{PA(11),PA(5)},{PA(11),PA(6)},{PA(11),PA(7)},{PA(12),PA(3)},{PA(12),PA(4)},{PA(12),PA(5)},{PA(12),PA(6)},{PA(12),PA(7)},{PB(8),PA(3)},{PB(8),PA(4)},{PB(8),PA(5)},{PB(8),PA(6)},{PB(8),PA(7)},{PF(0),PA(3)},{PF(0),PA(4)},{PF(0),PA(5)},{PF(0),PA(6)},{PF(0),PA(7)},{PF(1),PA(3)},{PF(1),PA(4)},{PF(1),PB(5)},{PF(1),PB(4)},{PF(1),PB(3)},{PF(3),PB(7)},{PF(3),PB(6)},{PF(3),PB(5)},{PF(3),PB(4)},{PF(3),PB(3)},{PA(0),PB(7)},{PA(0),PB(6)},{PA(0),PB(5)},{PA(0),PB(4)},{PA(0),PB(3)},{PA(1),PB(7)},{PA(1),PB(6)},{PA(1),PB(5)},{PA(1),PB(4)},{PA(1),PB(3)},{PA(2),PB(7)},{PA(2),PB(6)},{PA(2),PB(5)},{PA(2),PB(4)},{PA(2),PB(3)},{PB(0),PB(7)},{PB(0),PB(6)},{PB(0),PB(5)},{PB(0),PB(4)},{PB(0),PB(3)},{PB(1),PB(7)},{PB(1),PB(6)},{PB(1),PB(5)},{PB(1),PB(4)},{PB(1),PB(3)},{PB(2),PB(7)},{PB(2),PB(6)},{PB(2),PB(5)},{PB(2),PB(4)},{PB(2),PB(3)},{PA(11),PB(7)},{PA(11),PB(6)},{PA(11),PB(5)},{PA(11),PB(4)},{PA(11),PB(3)},{PA(12),PB(7)},{PA(12),PB(6)},{PA(12),PB(5)},{PA(12),PB(4)},{PA(12),PB(3)},{PB(8),PB(7)},{PB(8),PB(6)},{PB(8),PB(5)},{PB(8),PB(4)},{PB(8),PB(3)},{PF(0),PB(7)},{PF(0),PB(6)},{PF(0),PB(5)},{PF(0),PB(4)},{PF(0),PB(3)},{PF(1),PB(7)},{PF(1),PB(6)},{PF(1),PA(15)},{PF(3),PA(15)},{PA(0),PA(15)},{PA(1),PA(15)},{PA(2),PA(15)},{PB(0),PA(15)},{PB(1),PA(15)},{PB(2),PA(15)},{PA(11),PA(15)},{PA(12),PA(15)},{PB(8),PA(15)},{PF(0),PA(15)}};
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
