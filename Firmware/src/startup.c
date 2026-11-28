#include "platform.h"
extern uint32_t _estack,_sidata,_sdata,_edata,_sbss,_ebss;
int main(void);
void SysTick_Handler(void);
void USB_LP_CAN1_RX0_IRQHandler(void);
void TIM2_IRQHandler(void);
static void hang(void) { motor_off(); for(;;) {} }
void Reset_Handler(void) {
    uint32_t *s=&_sidata;
    for(uint32_t *p=&_sdata;p<&_edata;) *p++=*s++;
    for(uint32_t *p=&_sbss;p<&_ebss;) *p++=0;
    main(); hang();
}
__attribute__((section(".vectors"),used))
void (*const vectors[76])(void)={
    [0]=(void(*)(void))&_estack,[1]=Reset_Handler,
    [2]=hang,[3]=hang,[4]=hang,[5]=hang,[6]=hang,[11]=hang,[12]=hang,[14]=hang,
    [15]=SysTick_Handler,[16+20]=USB_LP_CAN1_RX0_IRQHandler,[16+28]=TIM2_IRQHandler
};
