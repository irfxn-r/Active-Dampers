#include "update.h"
#include <string.h>
void update_init(Update *u,uint32_t board) { memset(u,0,sizeof(*u)); u->board=board; }
void update_frame(Update *u,const UpdateIO *io,const Frame *f,Frame *r) {
    memset(r,0,sizeof(*r)); r->len=8; r->data[0]=f->len?f->data[0]:255;
    uint8_t e=0;
    if(f->len!=8) e=1;
    else switch(f->data[0]) {
    case 0: break;
    case 1: {
        uint32_t n=get32(f->data+4);
        if(f->data[1]!=u->board || f->data[2]!=1 || f->data[3] || n<256 || n>APP_LIMIT || (n&1)) { e=1; break; }
        u->length=n; u->offset=0; u->sequence=0; u->state=1; break;
    }
    case 2:
        if(u->state!=1) { e=2; break; }
        u->crc=get32(f->data+4); u->state=0;
        /* Invalidate before touching any application page. Calibration is separate. */
        if(!io->erase(META_BASE)) { e=3; break; }
        for(uint32_t a=APP_BASE;a<APP_BASE+u->length;a+=1024) {
            io->feed(); if(!io->erase(a)) { e=3; break; }
        }
        if(!e) u->state=2;
        break;
    case 3: {
        uint16_t seq=get16(f->data+1);
        if(u->state!=2) { e=2; break; }
        unsigned n=u->length-u->offset>=4?4:(unsigned)(u->length-u->offset);
        if(seq!=u->sequence || !n) {
            if(u->sequence && seq==(uint16_t)(u->sequence-1)) {
                uint32_t off=(uint32_t)seq*4; unsigned oldn=u->length-off>=4?4:(unsigned)(u->length-off);
                if(memcmp(io->app+off,f->data+3,oldn)==0) break;
            }
            e=2; break;
        }
        if(!io->write(APP_BASE+u->offset,f->data+3,n)) { e=3; u->state=0; break; }
        u->offset+=n; u->sequence++; break;
    }
    case 4: {
        if(u->state==3) break; /* Lost commit ACK is harmless. */
        if(u->state!=2 || u->offset!=u->length) { e=2; break; }
        Image h={IMAGE_MAGIC,u->board,u->length,u->crc,1,0};
        h.header_crc=crc32(&h,offsetof(Image,header_crc));
        if(!image_valid(&h,io->app,u->board)) { e=4; u->state=0; break; }
        /* Body first, magic LAST: any interruption leaves no valid image marker. */
        if(!io->write(META_BASE+4,((uint8_t*)&h)+4,sizeof(h)-4) ||
           !io->write(META_BASE,&h.magic,4)) { e=3; u->state=0; break; }
        u->state=3; break;
    }
    default: e=1; break;
    }
    r->data[1]=e; put16(r->data+2,u->sequence); put32(r->data+4,u->offset);
}
