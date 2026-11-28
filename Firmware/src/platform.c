#include "platform.h"
#include <string.h>
#ifndef HSE_HZ
#define HSE_HZ 0
#endif
static volatile uint32_t ticks,step_count,step_hz,phase,motor_refresh;
static volatile uint8_t rx_head,rx_tail;
static volatile bool overflow;
static Frame rx[32];
static uint8_t node,imu_addr;
static uint32_t cpu_hz;
static void pin(GPIO_TypeDef *g,unsigned p,unsigned mode) {
    volatile uint32_t *r=p<8?&g->CRL:&g->CRH; unsigned shift=(p%8)*4;
    *r=(*r&~(15u<<shift))|(mode<<shift);
}
static void out(GPIO_TypeDef *g,unsigned p,bool high) { g->BSRR=1u<<(p+(high?0:16)); }
static bool in(GPIO_TypeDef *g,unsigned p) { return (g->IDR&(1u<<p))!=0; }
uint32_t millis(void) { return ticks; }
void SysTick_Handler(void) { ticks++; }
void delay_ms(uint32_t ms) { uint32_t s=ticks; while(ticks-s<ms) {} }
static void us(unsigned n) {
    uint32_t start=DWT->CYCCNT; uint32_t cycles=(cpu_hz/1000000)*n;
    while((uint32_t)(DWT->CYCCNT-start)<cycles) {}
}
void motor_off(void) {
    step_hz=0; out(GPIOB,1,false); out(GPIOB,11,true);
}
void TIM2_IRQHandler(void) {
    TIM2->SR=0;
    out(GPIOB,1,false);
    if(!step_hz) return;
    if(ticks-motor_refresh>100) { motor_off(); return; }
    phase+=step_hz;
    if(phase>=20000) { phase-=20000; out(GPIOB,1,true); step_count++; }
}
uint32_t motor_steps(void) { return step_count; }
void motor_run(int dir,uint32_t speed,bool reverse) {
    if(BOARD!=1 || !dir) { motor_off(); return; }
    /* Stop STEP before changing direction. The next tick gives >50 us setup. */
    if(in(GPIOA,7)!=((dir>0)^reverse)) { step_hz=0; out(GPIOB,1,false); out(GPIOA,7,(dir>0)^reverse); phase=0; }
    motor_refresh=ticks; out(GPIOB,11,false);
    step_hz=speed>800?800:speed;
}
static bool wait_reg(volatile uint32_t *reg,uint32_t mask,bool set,uint32_t ms) {
    uint32_t s=ticks;
    while(((*reg&mask)!=0)!=set) if(ticks-s>=ms) return false;
    return true;
}
void platform_init(void) {
    SCB->VTOR=(uint32_t)vectors; /* declaration below comes from linker symbol */
    RCC->APB2ENR=RCC_APB2ENR_AFIOEN|RCC_APB2ENR_IOPAEN|RCC_APB2ENR_IOPBEN|RCC_APB2ENR_IOPCEN;
    /* Establish the active-low driver disable latch before making it an output. */
    out(GPIOB,11,true); pin(GPIOB,11,2); out(GPIOB,1,false); pin(GPIOB,1,2);
    out(GPIOA,6,false); pin(GPIOA,6,2); out(GPIOA,7,false); pin(GPIOA,7,2);
    FLASH->ACR=FLASH_ACR_PRFTBE|FLASH_ACR_LATENCY_2;
    RCC->CFGR=RCC_CFGR_PPRE1_DIV2;
    cpu_hz=64000000;
#if HSE_HZ == 8000000 || HSE_HZ == 12000000 || HSE_HZ == 16000000
    RCC->CR|=RCC_CR_HSEON;
    /* No CAN on a guessed/failing external clock; watchdog resets safely. */
    for(uint32_t n=0; !(RCC->CR&RCC_CR_HSERDY); n++) if(n>2000000) for(;;) {}
    RCC->CFGR|=RCC_CFGR_PLLSRC;
#if HSE_HZ == 12000000
    RCC->CFGR|=RCC_CFGR_PLLMULL6;
#else
    RCC->CFGR|=RCC_CFGR_PLLMULL9;
#endif
#if HSE_HZ == 16000000
    RCC->CFGR|=RCC_CFGR_PLLXTPRE;
#endif
    cpu_hz=72000000;
#else
    RCC->CFGR|=RCC_CFGR_PLLMULL16;
#endif
    RCC->CR|=RCC_CR_PLLON; while(!(RCC->CR&RCC_CR_PLLRDY)) {}
    RCC->CFGR|=RCC_CFGR_SW_PLL; while((RCC->CFGR&RCC_CFGR_SWS)!=RCC_CFGR_SWS_PLL) {}
    CoreDebug->DEMCR|=CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CTRL|=DWT_CTRL_CYCCNTENA_Msk;
    SysTick_Config(cpu_hz/1000);
    /* Disable JTAG only, retaining PA13/PA14 SWD and PB3 trace. */
    AFIO->MAPR=AFIO_MAPR_SWJ_CFG_JTAGDISABLE;
    if(BOARD==1) {
        for(unsigned p=13;p<=15;p++) { out(GPIOB,p,true); pin(GPIOB,p,8); }
        us(20); node=(uint8_t)((~GPIOB->IDR>>13)&7);
        out(GPIOC,14,false); pin(GPIOC,14,2);
        pin(GPIOB,10,4); pin(GPIOB,2,4);
        out(GPIOA,8,false); pin(GPIOA,8,2);
        AFIO->MAPR=AFIO_MAPR_SWJ_CFG_JTAGDISABLE|AFIO_MAPR_CAN_REMAP_REMAP2;
        pin(GPIOB,8,8); out(GPIOB,8,true); pin(GPIOB,9,0xb);
        RCC->APB2ENR|=RCC_APB2ENR_USART1EN;
        out(GPIOA,9,true); pin(GPIOA,9,8);
        USART1->BRR=(cpu_hz+57600)/115200;
        USART1->CR3=USART_CR3_HDSEL;
        USART1->CR1=USART_CR1_UE|USART_CR1_RE;
        RCC->APB1ENR|=RCC_APB1ENR_TIM2EN;
        TIM2->PSC=cpu_hz/1000000-1; TIM2->ARR=49; TIM2->EGR=1; TIM2->SR=0;
        TIM2->DIER=1; NVIC_SetPriority(TIM2_IRQn,0); NVIC_EnableIRQ(TIM2_IRQn); TIM2->CR1=1;
    } else {
        for(unsigned p=3;p<=5;p++) { out(GPIOA,p,true); pin(GPIOA,p,8); }
        us(20); node=(uint8_t)(8|((~GPIOA->IDR>>3)&7));
        /* TCAN3413 pin 5 is VIO on this revision, supplied by PA9. */
        out(GPIOA,10,true); pin(GPIOA,10,2);
        out(GPIOA,9,true); pin(GPIOA,9,2); delay_ms(2); out(GPIOA,10,false);
        pin(GPIOA,11,8); out(GPIOA,11,true); pin(GPIOA,12,0xb);
        pin(GPIOB,4,4); pin(GPIOB,5,4);
    }
    /* Software open-drain I2C avoids the STM32F1 two-byte receiver corner case. */
    out(GPIOB,6,true); out(GPIOB,7,true); pin(GPIOB,6,6); pin(GPIOB,7,6);
    RCC->APB1ENR|=RCC_APB1ENR_CAN1EN;
    CAN1->MCR=CAN_MCR_INRQ|CAN_MCR_ABOM|CAN_MCR_NART;
    while(!(CAN1->MSR&CAN_MSR_INAK)) {}
    /* 250 kbit/s, 16 tq, 87.5% sample point, SJW=1; APB1=32/36 MHz. */
    CAN1->BTR=(12u<<16)|(1u<<20)|((cpu_hz/2/250000/16)-1);
    CAN1->FMR=CAN_FMR_FINIT; CAN1->FM1R=0; CAN1->FS1R=1; CAN1->FFA1R=0;
    CAN1->sFilterRegister[0].FR1=0; CAN1->sFilterRegister[0].FR2=0;
    CAN1->FA1R=1; CAN1->FMR=0;
    CAN1->IER=CAN_IER_FMPIE0|CAN_IER_FOVIE0;
    NVIC_SetPriority(USB_LP_CAN1_RX0_IRQn,2); NVIC_EnableIRQ(USB_LP_CAN1_RX0_IRQn);
    CAN1->MCR&=~CAN_MCR_INRQ;
    if(!wait_reg(&CAN1->MSR,CAN_MSR_INAK,false,100)) for(;;) {}
}
uint8_t node_id(void) { return node; }
void USB_LP_CAN1_RX0_IRQHandler(void) {
    if(CAN1->RF0R&CAN_RF0R_FOVR0) { overflow=true; CAN1->RF0R=CAN_RF0R_FOVR0; }
    while(CAN1->RF0R&CAN_RF0R_FMP0) {
        uint32_t id=CAN1->sFIFOMailBox[0].RIR;
        uint8_t next=(uint8_t)((rx_head+1)&31);
        if(!(id&6u)) {
            if(next==rx_tail) overflow=true;
            else {
                Frame *f=&rx[rx_head]; f->id=(uint16_t)(id>>21);
                f->len=(uint8_t)(CAN1->sFIFOMailBox[0].RDTR&15);
                uint32_t a=CAN1->sFIFOMailBox[0].RDLR,b=CAN1->sFIFOMailBox[0].RDHR;
                put32(f->data,a); put32(f->data+4,b); __DMB(); rx_head=next;
            }
        }
        CAN1->RF0R=CAN_RF0R_RFOM0;
    }
}
bool can_receive(Frame *f) {
    if(rx_tail==rx_head) return false;
    *f=rx[rx_tail]; __DMB(); rx_tail=(uint8_t)((rx_tail+1)&31); return true;
}
bool can_fault(void) { return overflow || (CAN1->ESR&CAN_ESR_BOFF); }
bool can_send(const Frame *f) {
    uint32_t ts=CAN1->TSR; unsigned m;
    if(ts&CAN_TSR_TME0) m=0; else if(ts&CAN_TSR_TME1) m=1; else if(ts&CAN_TSR_TME2) m=2; else return false;
    CAN1->sTxMailBox[m].TDTR=f->len;
    CAN1->sTxMailBox[m].TDLR=get32(f->data); CAN1->sTxMailBox[m].TDHR=get32(f->data+4);
    CAN1->sTxMailBox[m].TIR=((uint32_t)f->id<<21)|1; return true;
}
static bool scl(bool high) {
    out(GPIOB,6,high);
    if(high) { uint32_t t=ticks; while(!in(GPIOB,6)) if(ticks-t>2) return false; }
    us(5); return true;
}
static void sda(bool high) { out(GPIOB,7,high); us(2); }
static void stop(void) { scl(false); sda(false); scl(true); sda(true); }
static bool start(void) { sda(true); if(!scl(true)) return false; if(!in(GPIOB,7)) return false; sda(false); return scl(false); }
static bool send_byte(uint8_t v) {
    for(unsigned i=0;i<8;i++) { sda((v&128)!=0); if(!scl(true)) return false; scl(false); v<<=1; }
    sda(true); if(!scl(true)) return false; bool ack=!in(GPIOB,7); scl(false); return ack;
}
bool bus_write(uint8_t a,uint8_t r,uint8_t v) {
    bool ok=start()&&send_byte((uint8_t)(a<<1))&&send_byte(r)&&send_byte(v); stop(); return ok;
}
bool bus_read(uint8_t a,uint8_t r,uint8_t *p,unsigned n) {
    bool ok=start()&&send_byte((uint8_t)(a<<1))&&send_byte(r)&&start()&&send_byte((uint8_t)((a<<1)|1));
    for(unsigned i=0;i<n && ok;i++) {
        uint8_t v=0; sda(true);
        for(unsigned j=0;j<8;j++) { if(!scl(true)) { ok=false; break; } v=(uint8_t)((v<<1)|in(GPIOB,7)); scl(false); }
        p[i]=v; sda(i+1==n); if(!scl(true)) ok=false; scl(false); sda(true);
    }
    stop(); return ok;
}
bool encoder_read(uint16_t *raw) {
    uint8_t b[3];
    if(!bus_read(0x36,0x0b,b,3) || (b[0]&0x38)!=0x20) return false;
    *raw=(uint16_t)(((b[1]&15)<<8)|b[2]); return true;
}
static uint8_t tcrc(const uint8_t *p,unsigned n) {
    uint8_t c=0;
    for(unsigned i=0;i<n;i++) { uint8_t v=p[i]; for(unsigned j=0;j<8;j++) { bool bit=((c>>7)^(v&1))!=0; c<<=1; if(bit)c^=7; v>>=1; } }
    return c;
}
static bool uart_send(const uint8_t *p,unsigned n) {
    /* This PCB has no external UART pull-up or TX/RX combining resistor.
       Drive only during our request; explicitly release to input/pull-up
       before the TMC's delayed reply. Do not leave AF push-pull enabled. */
    us(50); /* TMC releases its output four bit-times after the last stop bit. */
    USART1->CR1=USART_CR1_UE|USART_CR1_TE;
    pin(GPIOA,9,0xb); bool ok=true;
    for(unsigned i=0;i<n;i++) {
        if(!wait_reg(&USART1->SR,USART_SR_TXE,true,5)) { ok=false; break; }
        USART1->DR=p[i];
    }
    if(ok) ok=wait_reg(&USART1->SR,USART_SR_TC,true,5);
    USART1->CR1=USART_CR1_UE|USART_CR1_RE;
    out(GPIOA,9,true); pin(GPIOA,9,8);
    (void)USART1->SR; (void)USART1->DR; return ok;
}
bool tmc_read(uint8_t reg,uint32_t *value) {
    uint8_t q[4]={5,0,reg,0},r[8]; q[3]=tcrc(q,3);
    if(!uart_send(q,4)) return false;
    for(unsigned i=0;i<8;i++) {
        if(!wait_reg(&USART1->SR,USART_SR_RXNE,true,10)) return false;
        uint32_t sr=USART1->SR; r[i]=(uint8_t)USART1->DR;
        if(sr&(USART_SR_ORE|USART_SR_FE|USART_SR_NE)) return false;
    }
    if(r[0]!=5 || r[1]!=255 || r[2]!=reg || tcrc(r,7)!=r[7]) return false;
    *value=((uint32_t)r[3]<<24)|((uint32_t)r[4]<<16)|((uint32_t)r[5]<<8)|r[6]; return true;
}
bool tmc_write(uint8_t reg,uint32_t value) {
    uint8_t q[8]={5,0,(uint8_t)(reg|128),(uint8_t)(value>>24),(uint8_t)(value>>16),(uint8_t)(value>>8),(uint8_t)value,0};
    q[7]=tcrc(q,7); bool ok=uart_send(q,8); delay_ms(2); return ok;
}
bool motor_config(uint32_t ma) {
    motor_off(); if(ma<50 || ma>300) return false;
    uint32_t before,after,gconf,chop;
    if(!tmc_read(2,&before)) return false;
    /* 0.1 ohm external shunts, vsense=1: full-scale RMS ~1060 mA.
       Round DOWN: calibration current never exceeds the requested nominal value. */
    uint32_t cs=(ma*32)/1061; if(!cs) return false; cs--;
    gconf=(1u<<6)|(1u<<7)|(1u<<2); /* UART, register microsteps, SpreadCycle. */
    chop=0x14020053u; /* 16 microsteps, vsense=1, interpolation, protections enabled. */
    if(!tmc_write(0,gconf) || !tmc_write(0x6c,chop) ||
       !tmc_write(0x10,(6u<<16)|(cs<<8)|cs) || !tmc_write(1,7)) return false;
    if(!tmc_read(2,&after) || ((after-before)&255)!=4) return false;
    uint32_t a,b; return tmc_read(0,&a)&&tmc_read(0x6c,&b)&&a==gconf&&b==chop;
}
bool imu_init(void) {
    uint8_t id=0; imu_addr=0;
    for(uint8_t a=0x6a;a<=0x6b;a++) if(bus_read(a,0x0f,&id,1)&&id==(BOARD==1?0x70:0x6a)) { imu_addr=a; break; }
    if(!imu_addr) return false;
    if(!bus_write(imu_addr,0x12,1)) return false;
    delay_ms(20);
    if(!bus_read(imu_addr,0x12,&id,1)||(id&1)) return false;
    if(!bus_write(imu_addr,0x12,0x44)) return false; /* BDU + auto increment */
    if(BOARD==1) {
        /* DSV: 120 Hz high performance, +/-2 g and +/-250 dps. */
        return bus_write(imu_addr,0x10,6)&&bus_write(imu_addr,0x11,6)&&
               bus_write(imu_addr,0x15,1)&&bus_write(imu_addr,0x17,0);
    }
    /* DSL: 104 Hz, +/-2 g, +/-250 dps. Separate maps, not interchangeable. */
    return bus_write(imu_addr,0x10,0x40)&&bus_write(imu_addr,0x11,0x40);
}
bool imu_read(uint8_t data[12]) {
    uint8_t status;
    if(!imu_addr || !bus_read(imu_addr,0x1e,&status,1)||(status&3)!=3) return false;
    return bus_read(imu_addr,0x22,data,12);
}
static bool flash_ready(void) {
    if(!wait_reg(&FLASH->SR,FLASH_SR_BSY,false,100)) return false;
    return !(FLASH->SR&(FLASH_SR_PGERR|FLASH_SR_WRPRTERR));
}
static void flash_unlock(void) {
    if(FLASH->CR&FLASH_CR_LOCK) { FLASH->KEYR=0x45670123; FLASH->KEYR=0xcdef89ab; }
    FLASH->SR=FLASH_SR_PGERR|FLASH_SR_WRPRTERR|FLASH_SR_EOP;
}
bool flash_erase(uint32_t a) {
    motor_off();
    if(a<APP_BASE || a>CONFIG_BASE || (a&1023)) return false;
    flash_unlock(); if(!flash_ready()) return false;
    FLASH->CR=FLASH_CR_PER; FLASH->AR=a; FLASH->CR|=FLASH_CR_STRT;
    bool ok=flash_ready(); FLASH->CR=FLASH_CR_LOCK; return ok;
}
bool flash_write(uint32_t a,const void *data,unsigned n) {
    motor_off();
    if(a<APP_BASE || a>0x08010000u || n>0x08010000u-a || (a&1) || (n&1)) return false;
    const uint8_t *p=data; flash_unlock(); if(!flash_ready()) return false;
    FLASH->CR=FLASH_CR_PG;
    for(unsigned i=0;i<n;i+=2) {
        *(volatile uint16_t *)(a+i)=get16(p+i);
        if(!flash_ready() || *(volatile uint16_t *)(a+i)!=get16(p+i)) { FLASH->CR=FLASH_CR_LOCK; return false; }
    }
    FLASH->CR=FLASH_CR_LOCK; return true;
}
bool save_settings(Settings *s) {
    settings_seal(s,BOARD);
    return flash_erase(CONFIG_BASE)&&flash_write(CONFIG_BASE+4,((uint8_t*)s)+4,sizeof(*s)-4)&&
        flash_write(CONFIG_BASE,&s->magic,4)&&settings_valid((const Settings*)CONFIG_BASE,BOARD);
}
void watchdog_start(void) { IWDG->KR=0x5555; IWDG->PR=4; IWDG->RLR=625; IWDG->KR=0xaaaa; IWDG->KR=0xcccc; }
void watchdog_feed(void) { IWDG->KR=0xaaaa; }
void boot_request(void) {
    motor_off(); __disable_irq();
    /* Reserved NOLOAD SRAM works on Daughter too, whose VBAT is not wired.
       Both linkers exclude these 16 bytes; software reset retains SRAM. */
    volatile uint32_t *flag=(volatile uint32_t*)0x20000000;
    flag[0]=0xadc0b007; flag[1]=~0xadc0b007u; __DSB(); NVIC_SystemReset();
}
bool boot_requested(void) {
    volatile uint32_t *flag=(volatile uint32_t*)0x20000000;
    bool yes=flag[0]==0xadc0b007 && flag[1]==~0xadc0b007u;
    flag[0]=flag[1]=0; return yes;
}
__attribute__((naked,noreturn)) static void jump_vectors(uint32_t sp __attribute__((unused)),uint32_t pc __attribute__((unused))) {
    __asm volatile("msr msp, r0\n cpsie i\n bx r1");
}
void app_jump(void) {
    motor_off(); __disable_irq(); SysTick->CTRL=0;
    CAN1->IER=0; CAN1->MCR|=CAN_MCR_INRQ; TIM2->CR1=0;
    for(unsigned i=0;i<8;i++) { NVIC->ICER[i]=~0u; NVIC->ICPR[i]=~0u; }
    /* Return clocks to reset state; application startup performs its own setup. */
    RCC->CFGR=0; while(RCC->CFGR&RCC_CFGR_SWS) {}
    RCC->CR&=~(RCC_CR_PLLON|RCC_CR_HSEON); SCB->VTOR=APP_BASE;
    uint32_t sp=*(uint32_t*)APP_BASE,pc=*(uint32_t*)(APP_BASE+4);
    __DSB(); __ISB(); jump_vectors(sp,pc);
}
