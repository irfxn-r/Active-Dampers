#pragma once
#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#define APP_BASE 0x08002000u
#define META_BASE 0x0800f800u
#define CONFIG_BASE 0x0800fc00u
#define APP_LIMIT (META_BASE-APP_BASE)
#define CONFIG_MAGIC 0x41444332u
#define IMAGE_MAGIC 0x41444932u
#define PROTOCOL_VERSION 1u
typedef struct { uint16_t id; uint8_t len, data[8]; } Frame;
typedef struct {
    uint32_t magic, version, board;
    int32_t span;                 /* Encoder counts from click zero to maximum. */
    uint32_t clicks, current_ma, max_counts, speed;
    uint32_t direction, reserved, crc;
} Settings;
typedef struct { uint32_t magic, board, length, crc, version, header_crc; } Image;
enum State { UNCALIBRATED, NEED_HOME, IDLE, MOVING, SEEK_ZERO, SEEK_END, VERIFY_ZERO, RANGE_READY, FAULT };
enum Error { OK, BAD_COMMAND, BAD_STATE, BAD_SENSOR, DRIVER_ERROR, LEASE_EXPIRED, TRAVEL_LIMIT, NO_TRAVEL, RANGE_MISMATCH, TRACKING_ERROR, STORAGE_ERROR, RX_OVERFLOW };
typedef struct {
    Settings cfg;
    enum State state;
    enum Error error;
    int32_t position, zero, end, leg_start, motion_anchor, target;
    uint16_t raw;
    bool seen, sensor_valid, referenced, homing_only, save_pending;
    uint32_t now, last_motion, leg_since, lease, steps, target_click;
    int drive;                   /* -1/0/+1; hardware DIR polarity is separate. */
} Control;
uint32_t crc32(const void *data, size_t size);
bool settings_valid(const Settings *s, uint32_t board);
void settings_seal(Settings *s, uint32_t board);
void control_init(Control *c, const Settings *s, uint32_t board);
void control_sample(Control *c, uint16_t raw, bool valid, uint32_t now);
void control_tick(Control *c, uint32_t now);
void control_stop(Control *c, enum Error error);
bool control_eol(Control *c, uint32_t ma, uint32_t turns, uint32_t speed, bool reverse);
bool control_home(Control *c);
bool control_clicks(Control *c, uint32_t clicks);
bool control_move(Control *c, uint32_t click);
bool image_valid(const Image *h, const uint8_t *data, uint32_t board);
uint16_t get16(const uint8_t *p);
uint32_t get32(const uint8_t *p);
void put16(uint8_t *p, uint16_t v);
void put32(uint8_t *p, uint32_t v);
