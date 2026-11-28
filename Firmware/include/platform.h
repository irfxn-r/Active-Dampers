#pragma once
#include "core.h"
#include "stm32f1xx.h"
#ifndef BOARD
#error BOARD must be 1 (Slave) or 2 (Daughter)
#endif
extern void (*const vectors[76])(void);
uint32_t millis(void);
void delay_ms(uint32_t ms);
void platform_init(void);
uint8_t node_id(void);
bool can_send(const Frame *f);
bool can_receive(Frame *f);
bool can_fault(void);
bool bus_read(uint8_t address,uint8_t reg,uint8_t *data,unsigned n);
bool bus_write(uint8_t address,uint8_t reg,uint8_t value);
bool tmc_read(uint8_t reg,uint32_t *value);
bool tmc_write(uint8_t reg,uint32_t value);
bool motor_config(uint32_t ma);
void motor_run(int dir,uint32_t speed,bool reverse);
uint32_t motor_steps(void);
void motor_off(void);
bool encoder_read(uint16_t *raw);
bool imu_init(void);
bool imu_read(uint8_t data[12]);
bool flash_erase(uint32_t address);
bool flash_write(uint32_t address,const void *data,unsigned length);
bool save_settings(Settings *s);
void watchdog_start(void);
void watchdog_feed(void);
void boot_request(void);
bool boot_requested(void);
void app_jump(void) __attribute__((noreturn));
