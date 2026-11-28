#include "core.h"
#include "update.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <limits.h>
static uint8_t flash[65536];
static int fail_after=-1,writes;
static bool erase(uint32_t a) {
    assert(a>=APP_BASE && a<=META_BASE); memset(flash+a-0x08000000,255,1024); return true;
}
static bool write_flash(uint32_t a,const void *p,unsigned n) {
    assert(a>=APP_BASE && a+n<=CONFIG_BASE);
    const uint8_t *s=p;
    for(unsigned i=0;i<n;i++) {
        if(fail_after>=0 && writes++==fail_after) return false;
        assert((flash[a-0x08000000+i]&s[i])==s[i]); flash[a-0x08000000+i]=s[i];
    } return true;
}
static void feed(void) {}
static Frame call(Update *u,const UpdateIO *io,uint8_t op,uint16_t seq,const uint8_t *data) {
    Frame f={.len=8,.data={op}},r;
    if(op==1) { f.data[1]=1; f.data[2]=1; put32(f.data+4,256); }
    if(op==2) put32(f.data+4,get32(data));
    if(op==3) { put16(f.data+1,seq); memcpy(f.data+3,data,4); }
    update_frame(u,io,&f,&r); return r;
}
static void update_tests(void) {
    uint8_t image[256]={0}; put32(image,0x20005000); put32(image+4,APP_BASE+129);
    uint8_t crc[4]; put32(crc,crc32(image,256));
    UpdateIO io={erase,write_flash,flash+0x2000,feed}; Update u; Frame r;
    for(int cut=0;cut<256;cut++) {
        memset(flash,255,sizeof(flash)); flash[0xfc00]=0x55;
        update_init(&u,1); call(&u,&io,1,0,0); call(&u,&io,2,0,crc);
        writes=0; fail_after=cut;
        for(uint16_t i=0;i<64;i++) {
            r=call(&u,&io,3,i,image+i*4); if(r.data[1]) break;
        }
        fail_after=-1;
        assert(!image_valid((Image*)(flash+0xf800),flash+0x2000,1));
        assert(flash[0xfc00]==0x55);
    }
    for(int cut=0;cut<25;cut++) {
        memset(flash,255,sizeof(flash)); flash[0xfc00]=0x55;
        update_init(&u,1); r=call(&u,&io,1,0,0); assert(!r.data[1]);
        r=call(&u,&io,2,0,crc); assert(!r.data[1]);
        assert(!image_valid((Image*)(flash+0xf800),flash+0x2000,1));
        for(uint16_t i=0;i<64;i++) {
            r=call(&u,&io,3,i,image+i*4); assert(!r.data[1]);
            r=call(&u,&io,3,i,image+i*4); assert(!r.data[1]); /* lost data ACK */
        }
        writes=0; fail_after=cut;
        r=call(&u,&io,4,0,0); fail_after=-1;
        bool valid=image_valid((Image*)(flash+0xf800),flash+0x2000,1);
        assert(valid==(cut>=24)); assert(flash[0xfc00]==0x55);
        if(valid) { r=call(&u,&io,4,0,0); assert(!r.data[1]); }
    }
    update_init(&u,1); r=call(&u,&io,3,0,image); assert(r.data[1]);
    r=call(&u,&io,1,0,0); assert(!r.data[1]); r=call(&u,&io,2,0,crc); assert(!r.data[1]);
    r=call(&u,&io,3,1,image); assert(r.data[1]);
    for(uint16_t i=0;i<64;i++) call(&u,&io,3,i,image+i*4);
    flash[0x2010]^=1; r=call(&u,&io,4,0,0); assert(r.data[1]==4);
    Image h={IMAGE_MAGIC,1,256,crc32(image,256),1,0}; h.header_crc=crc32(&h,20);
    assert(image_valid(&h,image,1)); assert(!image_valid(&h,image,2));
    put32(image,0x20005008); h.crc=crc32(image,256); h.header_crc=crc32(&h,20);
    assert(!image_valid(&h,image,1));
    Frame bad={.len=7,.data={1}},reply; update_frame(&u,&io,&bad,&reply); assert(reply.data[1]==1);
    bad.len=8; bad.data[1]=2; bad.data[2]=1; put32(bad.data+4,256);
    update_frame(&u,&io,&bad,&reply); assert(reply.data[1]==1);
    bad.data[1]=1; put32(bad.data+4,APP_LIMIT+2);
    update_frame(&u,&io,&bad,&reply); assert(reply.data[1]==1);
    puts("CAN update: bounds, ordering, ACK retries, CRC, board, vectors, 256 data + 25 commit interruptions, config preservation passed");
}
static uint32_t time_ms;
static int shaft;
static void simulate(Control *c,unsigned ms,bool renew) {
    for(unsigned t=0;t<ms;t+=5) {
        time_ms+=5;
        shaft+=c->drive*8;
        if(shaft<0) shaft=0;
        if(shaft>5000) shaft=5000;
        if(renew)c->lease=time_ms;
        control_sample(c,(uint16_t)(shaft&4095),true,time_ms);
        c->steps+=2; control_tick(c,time_ms);
    }
}
static void control_tests(void) {
    Control c; Settings blank={0}; control_init(&c,&blank,1);
    assert(c.state==UNCALIBRATED && !control_move(&c,1));
    shaft=2000; time_ms=0; control_sample(&c,2000,true,0);
    assert(!control_eol(&c,301,2,400,false));
    assert(control_eol(&c,150,2,400,false));
    simulate(&c,16000,true);
    assert(c.state==RANGE_READY && c.referenced && c.cfg.span==5000 && c.drive==0);
    assert(!control_move(&c,1)); assert(!control_clicks(&c,0));
    assert(control_clicks(&c,20)); settings_seal(&c.cfg,1);
    assert(settings_valid(&c.cfg,1)); assert(!settings_valid(&c.cfg,2));
    assert(control_move(&c,10)); simulate(&c,3000,true);
    assert(c.state==IDLE && c.position>2480 && c.position<2520);
    assert(!control_move(&c,21));
    Control reboot; control_init(&reboot,&c.cfg,1);
    assert(reboot.state==NEED_HOME && !reboot.referenced && !control_move(&reboot,1));
    assert(control_move(&c,20)); control_tick(&c,time_ms+2001);
    assert(c.state==FAULT && c.error==LEASE_EXPIRED && c.drive==0 && !c.referenced);
    control_stop(&c,OK); assert(c.state==FAULT && c.error==LEASE_EXPIRED);
    control_sample(&c,(uint16_t)(shaft&4095),false,time_ms);
    assert(c.error==BAD_SENSOR && !c.drive);
    Settings corrupt=c.cfg; corrupt.span=INT_MIN; assert(!settings_valid(&corrupt,1));
    control_init(&c,&blank,1); control_sample(&c,4090,true,0); control_sample(&c,5,true,5);
    assert(c.position==4101);
    /* Static disconnected coupling must never be accepted as a full range. */
    control_init(&c,&blank,1); control_sample(&c,0,true,0); assert(control_eol(&c,100,2,200,false));
    for(unsigned t=5;t<3000;t+=5) { c.lease=t; control_sample(&c,0,true,t); control_tick(&c,t); }
    assert(c.state==FAULT && c.error==NO_TRAVEL && !c.drive);
    /* Continuous travel exceeding the explicit limit aborts rather than wrapping. */
    control_init(&c,&blank,1); control_sample(&c,0,true,0); assert(control_eol(&c,100,1,200,false));
    for(unsigned t=5;t<15000 && c.state!=FAULT;t+=5) {
        c.lease=t; control_sample(&c,(uint16_t)(((int)t*2)&4095),true,t); control_tick(&c,t);
    }
    assert(c.state==FAULT && c.error==TRAVEL_LIMIT && !c.drive);
    /* Reversed encoder direction is legal; click counts still increase from zero. */
    control_init(&c,&blank,1); shaft=2000; time_ms=0; control_sample(&c,(uint16_t)((-shaft)&4095),true,0);
    assert(control_eol(&c,100,2,200,false));
    for(unsigned t=0;t<16000;t+=5) {
        time_ms+=5; shaft+=c.drive*8; if(shaft<0) shaft=0;
        if(shaft>5000) shaft=5000;
        c.lease=time_ms; control_sample(&c,(uint16_t)((-shaft)&4095),true,time_ms); control_tick(&c,time_ms);
    }
    assert(c.state==RANGE_READY && c.cfg.span==-5000);
    assert(control_clicks(&c,20)); assert(control_move(&c,10)); control_tick(&c,time_ms+5); assert(c.drive==1);
    /* Repeated commands renew communications but cannot hide lack of motion. */
    for(unsigned i=0;i<200 && c.state!=FAULT;i++) {
        time_ms+=5; c.now=time_ms;
        assert(control_move(&c,10));
        control_sample(&c,(uint16_t)((-shaft)&4095),true,time_ms); control_tick(&c,time_ms);
    }
    assert(c.state==FAULT && c.error==TRACKING_ERROR);
    puts("Click control: EOL round trip, wrap, explicit click count, movement, limits, reboot, timeout, magnet fault passed");
}
int main(void) {
    assert(crc32("123456789",9)==0xcbf43926u);
    control_tests(); update_tests(); puts("All firmware logic tests passed."); return 0;
}
