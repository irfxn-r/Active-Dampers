#include "core.h"
#include <string.h>
#include <stdlib.h>
uint16_t get16(const uint8_t *p) { return (uint16_t)(p[0]|((uint16_t)p[1]<<8)); }
uint32_t get32(const uint8_t *p) { return (uint32_t)get16(p)|((uint32_t)get16(p+2)<<16); }
void put16(uint8_t *p,uint16_t v) { p[0]=(uint8_t)v; p[1]=(uint8_t)(v>>8); }
void put32(uint8_t *p,uint32_t v) { put16(p,(uint16_t)v); put16(p+2,(uint16_t)(v>>16)); }
uint32_t crc32(const void *data,size_t n) {
    const uint8_t *p=data; uint32_t c=~0u;
    while(n--) { c^=*p++; for(unsigned j=0;j<8;j++) c=(c>>1)^((0u-(c&1u))&0xedb88320u); }
    return ~c;
}
bool settings_valid(const Settings *s,uint32_t board) {
    return s->magic==CONFIG_MAGIC && s->version==1 && s->board==board &&
        s->span>=-16*4096 && s->span<=16*4096 && abs(s->span)>=64 &&
        s->clicks<=200 && s->current_ma>=50 && s->current_ma<=300 &&
        s->max_counts>=4096 && s->max_counts<=16*4096 &&
        (uint32_t)abs(s->span)<=s->max_counts && s->speed>=100 && s->speed<=800 &&
        s->direction<=1 && s->crc==crc32(s,offsetof(Settings,crc));
}
void settings_seal(Settings *s,uint32_t board) {
    s->magic=CONFIG_MAGIC; s->version=1; s->board=board;
    s->crc=crc32(s,offsetof(Settings,crc));
}
void control_init(Control *c,const Settings *s,uint32_t board) {
    memset(c,0,sizeof(*c));
    if(settings_valid(s,board)) { c->cfg=*s; c->state=NEED_HOME; }
    else c->state=UNCALIBRATED;
}
void control_stop(Control *c,enum Error e) {
    if(e==OK && c->state==FAULT) { c->drive=0; return; }
    c->drive=0; c->error=e;
    if(e!=OK) { c->referenced=false; c->state=FAULT; }
    else { c->state=c->referenced?(c->cfg.clicks?IDLE:RANGE_READY):(c->cfg.span?NEED_HOME:UNCALIBRATED); }
}
static void leg(Control *c,enum State s,int d) {
    c->state=s; c->drive=d; c->leg_start=c->position;
    c->motion_anchor=c->position; c->last_motion=c->leg_since=c->now;
    c->steps=0;
}
void control_sample(Control *c,uint16_t raw,bool valid,uint32_t now) {
    c->now=now;
    c->sensor_valid=valid && raw<=4095;
    if(!c->sensor_valid) { control_stop(c,BAD_SENSOR); return; }
    if(!c->seen) { c->raw=raw; c->seen=true; c->position=raw; c->motion_anchor=raw; return; }
    int32_t d=(int32_t)raw-c->raw;
    if(d>2048) d-=4096;
    if(d< -2048) d+=4096;
    c->raw=raw;
    /* At 5 ms sampling, >1/8 revolution is impossible at the allowed speed. */
    if(abs(d)>512) { c->sensor_valid=false; control_stop(c,BAD_SENSOR); return; }
    c->position+=d;
    if(abs(c->position-c->motion_anchor)>=8) {
        c->last_motion=now; c->motion_anchor=c->position;
    }
}
bool control_eol(Control *c,uint32_t ma,uint32_t turns,uint32_t speed,bool reverse) {
    if(c->drive || !c->sensor_valid || ma<50 || ma>300 || turns<1 || turns>16 || speed<100 || speed>800) return false;
    memset(&c->cfg,0,sizeof(c->cfg));
    c->cfg.current_ma=ma; c->cfg.max_counts=turns*4096; c->cfg.speed=speed; c->cfg.direction=reverse;
    c->referenced=false; c->error=OK; c->homing_only=false; c->lease=c->now;
    leg(c,SEEK_ZERO,-1); return true;
}
bool control_home(Control *c) {
    if(c->drive || !c->sensor_valid || !c->cfg.span) return false;
    c->error=OK; c->referenced=false; c->homing_only=true; c->lease=c->now;
    leg(c,SEEK_ZERO,-1); return true;
}
bool control_clicks(Control *c,uint32_t clicks) {
    if(c->state!=RANGE_READY || !c->referenced || clicks<1 || clicks>200 ||
       (uint32_t)abs(c->cfg.span)/clicks<16) return false;
    c->cfg.clicks=clicks; c->state=IDLE; c->save_pending=true; return true;
}
bool control_move(Control *c,uint32_t click) {
    if(!c->referenced || !c->cfg.clicks || click>c->cfg.clicks ||
       (c->state!=IDLE && c->state!=MOVING)) return false;
    c->target=c->zero+(int32_t)(((int64_t)c->cfg.span*click)/c->cfg.clicks);
    c->target_click=click; c->lease=c->now;
    /* Streaming/repeated targets must not mask a stalled shaft or reset the
       maximum continuous movement duration. Only real encoder motion renews it. */
    if(c->state!=MOVING) { c->last_motion=c->now; c->leg_since=c->now; }
    c->state=MOVING; c->drive=0; return true;
}
void control_tick(Control *c,uint32_t now) {
    c->now=now;
    bool seek=c->state==SEEK_ZERO||c->state==SEEK_END||c->state==VERIFY_ZERO;
    if(!seek && c->state!=MOVING) return;
    if(now-c->lease>2000) { control_stop(c,LEASE_EXPIRED); return; }
    if(now-c->leg_since>60000) { control_stop(c,TRAVEL_LIMIT); return; }
    if(seek) {
        if((uint32_t)abs(c->position-c->leg_start)>c->cfg.max_counts || c->steps>120000) {
            control_stop(c,TRAVEL_LIMIT); return;
        }
        if(now-c->last_motion<600 || now-c->leg_since<800) return;
        c->drive=0;
        if(c->state==SEEK_ZERO) {
            c->zero=c->position;
            if(c->homing_only) {
                c->referenced=true; c->target_click=0;
                c->state=c->cfg.clicks?IDLE:RANGE_READY;
            } else leg(c,SEEK_END,1);
        } else if(c->state==SEEK_END) {
            c->end=c->position;
            if(abs(c->end-c->zero)<64) { control_stop(c,NO_TRAVEL); return; }
            leg(c,VERIFY_ZERO,-1);
        } else {
            int32_t span=c->end-c->zero;
            int32_t tolerance=abs(span)/100+16;
            if(abs(c->position-c->zero)>tolerance) { control_stop(c,RANGE_MISMATCH); return; }
            c->cfg.span=span; c->zero=c->position; c->referenced=true;
            c->state=RANGE_READY; c->save_pending=true;
        }
    } else {
        int32_t e=c->target-c->position;
        if(abs(e)<=8) { c->drive=0; c->state=IDLE; return; }
        if(now-c->last_motion>600) { control_stop(c,TRACKING_ERROR); return; }
        int sign=c->cfg.span>0?1:-1;
        c->drive=e*sign>0?1:-1;
        int32_t p=(c->position-c->zero)*sign;
        if(p< -32 || p>abs(c->cfg.span)+32) control_stop(c,TRACKING_ERROR);
    }
}
bool image_valid(const Image *h,const uint8_t *data,uint32_t board) {
    if(h->magic!=IMAGE_MAGIC || h->board!=board || h->version!=1 || h->length<256 || h->length>APP_LIMIT ||
       (h->length&1u) || h->header_crc!=crc32(h,offsetof(Image,header_crc))) return false;
    uint32_t sp=get32(data), pc=get32(data+4);
    if(sp<0x20000008u || sp>0x20005000u || (sp&7u) || !(pc&1u) ||
       (pc&~1u)<APP_BASE || (pc&~1u)>=APP_BASE+h->length) return false;
    return h->crc==crc32(data,h->length);
}
