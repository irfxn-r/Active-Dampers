#include "platform.h"
#include <string.h>
static Control c;
static bool driver_ready,imu_ready;
static uint32_t imu_last;
static Frame previous,previous_reply;
static bool have_previous;
static void status(void) {
    Frame s={.id=(uint16_t)(0x400+node_id()),.len=8};
    s.data[0]=1; s.data[1]=BOARD; s.data[2]=(uint8_t)c.state; s.data[3]=(uint8_t)c.error;
    s.data[4]=(uint8_t)c.cfg.clicks; s.data[5]=(uint8_t)c.target_click;
    s.data[6]=(uint8_t)((c.referenced?1:0)|(driver_ready?2:0)|((imu_ready&&millis()-imu_last<100)?4:0));
    s.data[7]=1; can_send(&s);
    s.id=(uint16_t)(0x420+node_id()); put32(s.data,(uint32_t)c.cfg.span);
    put32(s.data+4,(uint32_t)(c.position-c.zero)); can_send(&s);
}
static void command(const Frame *f) {
    Frame r={.id=(uint16_t)(0x620+node_id()),.len=8};
    if(f->len!=8) { r.data[0]=255; r.data[2]=BAD_COMMAND; can_send(&r); return; }
    /* Same transaction + same bytes: retransmit ACK, do not repeat motion/erase. */
    if(have_previous && !memcmp(f->data,previous.data,8)) { can_send(&previous_reply); return; }
    uint8_t op=f->data[0]; bool ok=false;
    r.data[0]=op; r.data[1]=f->data[1];
    switch(op) {
    case 0: ok=true; status(); break;
    case 1: c.lease=millis(); ok=true; break;
    case 2: motor_off(); control_stop(&c,OK); ok=true; break;
    case 3:
        if(BOARD==1 && c.drive==0 && c.sensor_valid) {
            uint32_t ma=get16(f->data+2),turns=f->data[4],speed=get16(f->data+5);
            if(ma>=50 && ma<=300 && turns>=1 && turns<=16 && speed>=100 && speed<=800 && f->data[7]<=1) {
                driver_ready=motor_config(ma);
                if(driver_ready && flash_erase(CONFIG_BASE)) ok=control_eol(&c,ma,turns,speed,f->data[7]!=0);
                else control_stop(&c,driver_ready?STORAGE_ERROR:DRIVER_ERROR);
            }
        } break;
    case 4:
        if(BOARD==1 && c.drive==0 && c.cfg.span && c.sensor_valid) {
            driver_ready=motor_config(c.cfg.current_ma);
            if(driver_ready) ok=control_home(&c); else control_stop(&c,DRIVER_ERROR);
        } break;
    case 5:
        if(BOARD==1 && control_clicks(&c,get16(f->data+2))) {
            c.save_pending=false; ok=save_settings(&c.cfg);
            if(!ok) control_stop(&c,STORAGE_ERROR);
        } break;
    case 6: if(BOARD==1 && driver_ready) ok=control_move(&c,get16(f->data+2)); break;
    case 0x7f:
        if(!memcmp(f->data+2,"BOOT",4)) {
            motor_off(); r.data[2]=0; can_send(&r); delay_ms(20); boot_request();
        } break;
    default: break;
    }
    r.data[2]=ok?OK:BAD_STATE; r.data[3]=(uint8_t)c.state;
    put32(r.data+4,(uint32_t)c.cfg.span);
    previous=*f; previous_reply=r; have_previous=true; can_send(&r);
}
int main(void) {
    platform_init(); watchdog_start();
    control_init(&c,(const Settings*)CONFIG_BASE,BOARD);
    if(BOARD==2) c.state=IDLE;
    imu_ready=imu_init();
    uint32_t sample=millis(),report=0,health=0,imu_sample=0,previous_steps=motor_steps(); uint8_t sequence=0;
    for(;;) {
        watchdog_feed();
        uint32_t now=millis(); Frame f;
        /* Bounded processing leaves time for encoder and motor supervision. */
        for(unsigned n=0;n<8 && can_receive(&f);n++) if(f.id==0x600+node_id()) command(&f);
        if(BOARD==1 && can_fault()) control_stop(&c,RX_OVERFLOW);
        if(now-sample>=5) {
            sample=now;
            if(BOARD==1) {
                uint16_t raw=0; bool valid=encoder_read(&raw); control_sample(&c,raw,valid,now);
                uint32_t steps=motor_steps(); c.steps+=steps-previous_steps; previous_steps=steps;
                control_tick(&c,now);
                if(c.drive && driver_ready) motor_run(c.drive,c.cfg.speed,c.cfg.direction!=0); else motor_off();
                if(c.save_pending) {
                    motor_off(); c.save_pending=false;
                    if(!save_settings(&c.cfg)) control_stop(&c,STORAGE_ERROR);
                }
            }
        }
        /* Cap network publication to 50 Hz per node: all eight sensor nodes
           must fit on the shared 250 kbit/s bus with room for service traffic. */
        if(now-imu_sample>=20) {
            imu_sample=now; uint8_t data[12];
            if(imu_ready && imu_read(data)) {
                imu_last=now;
                Frame g={.id=(uint16_t)(0x440+node_id()),.len=8},a={.id=(uint16_t)(0x460+node_id()),.len=8};
                g.data[0]=a.data[0]=sequence++; g.data[1]=a.data[1]=50;
                memcpy(g.data+2,data,6); memcpy(a.data+2,data+6,6);
                can_send(&g); can_send(&a);
            }
        }
        if(BOARD==1 && c.drive && now-health>=100) {
            health=now; uint32_t ds,gs;
            if(!tmc_read(0x6f,&ds)||!tmc_read(1,&gs)||(ds&0x33fu)||(gs&7u)) {
                driver_ready=false; control_stop(&c,DRIVER_ERROR); motor_off();
            }
        }
        if(now-report>=100) { report=now; status(); }
    }
}
