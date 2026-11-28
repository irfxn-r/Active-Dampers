#pragma once
#include "core.h"
typedef struct {
    bool (*erase)(uint32_t);
    bool (*write)(uint32_t,const void *,unsigned);
    const uint8_t *app;
    void (*feed)(void);
} UpdateIO;
typedef struct { uint32_t length, crc, offset, board; uint16_t sequence; uint8_t state; } Update;
void update_init(Update *u,uint32_t board);
/* reply status: 0 OK, 1 malformed, 2 state/order, 3 flash, 4 invalid image */
void update_frame(Update *u,const UpdateIO *io,const Frame *f,Frame *reply);
