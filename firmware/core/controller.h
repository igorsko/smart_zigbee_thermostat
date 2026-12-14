/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef SZT_CONTROLLER_H
#define SZT_CONTROLLER_H
#include "sensor_registry.h"
#include "thermostat.h"

typedef struct {
    szt_registry sensors;
    szt_demand demand;
    bool enabled;
    int32_t target;
    int32_t hysteresis;
    uint64_t max_age_ms;
} szt_controller;

typedef struct {
    bool temperature_valid;
    int32_t temperature;
    szt_demand demand;
} szt_snapshot;

/* Logical controller only: no appliance or GPIO output. Single owner. */
bool szt_controller_init(szt_controller *c, int32_t target,
                         int32_t hysteresis, uint64_t max_age_ms);
szt_snapshot szt_controller_tick(szt_controller *c, uint64_t now_ms);
/* Explicit acknowledgment, only while disabled and with a valid fresh reading. */
bool szt_controller_acknowledge(szt_controller *c, uint64_t now_ms);
#endif
