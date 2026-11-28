#include "platform.h"
#include "update.h"
int main(void) {
    platform_init(); watchdog_start(); motor_off();
    bool stay=boot_requested(); uint32_t start=millis(),last=0;
    Update u; update_init(&u,BOARD);
    UpdateIO io={flash_erase,flash_write,(const uint8_t*)APP_BASE,watchdog_feed};
    for(;;) {
        watchdog_feed(); motor_off(); Frame f,r;
        if(can_receive(&f) && f.id==0x700+node_id()) {
            stay=true;
            if(f.len==8 && f.data[0]==5 && u.state!=1 && u.state!=2 &&
               image_valid((const Image*)META_BASE,(const uint8_t*)APP_BASE,BOARD)) app_jump();
            update_frame(&u,&io,&f,&r); r.id=(uint16_t)(0x710+node_id()); can_send(&r);
        }
        if(millis()-last>=500) {
            last=millis(); Frame b={.id=(uint16_t)(0x730+node_id()),.len=8,.data={0x42,BOARD,1}};
            b.data[3]=u.state; put32(b.data+4,u.offset); can_send(&b);
        }
        if(!stay && millis()-start>750 && image_valid((const Image*)META_BASE,(const uint8_t*)APP_BASE,BOARD)) app_jump();
    }
}
