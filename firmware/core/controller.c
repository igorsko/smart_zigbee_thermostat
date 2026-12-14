/* SPDX-License-Identifier: GPL-3.0-only */
#include "controller.h"

static bool config_valid(const szt_controller *c)
{
    return c && c->target >= 500 && c->target <= 3500 &&
           c->hysteresis >= 200 && c->hysteresis <= 1000 &&
           c->max_age_ms > 0;
}

bool szt_controller_init(szt_controller *c, int32_t target,
                         int32_t hysteresis, uint64_t max_age_ms)
{
    if (!c)
        return false;
    *c = (szt_controller){.target = target, .hysteresis = hysteresis,
                          .max_age_ms = max_age_ms, .demand = SZT_FAULT};
    if (!config_valid(c))
        return false;
    c->demand = SZT_IDLE;
    return true;
}

szt_snapshot szt_controller_tick(szt_controller *c, uint64_t now_ms)
{
    szt_snapshot s = {.demand = SZT_FAULT};
    if (!c)
        return s;
    if (!config_valid(c)) {
        c->demand = SZT_FAULT;
        return s;
    }
    s.temperature_valid = szt_registry_temperature(&c->sensors, now_ms,
                                                    c->max_age_ms, &s.temperature);
    c->demand = szt_modulation_policy(c->demand, c->enabled,
                                    s.temperature_valid, s.temperature,
                                    c->target, c->hysteresis);
    s.demand = c->demand;
    return s;
}

bool szt_controller_acknowledge(szt_controller *c, uint64_t now_ms)
{
    int32_t temperature;
    if (!config_valid(c) || c->enabled || c->demand != SZT_FAULT ||
        !szt_registry_temperature(&c->sensors, now_ms, c->max_age_ms, &temperature))
        return false;
    c->demand = SZT_IDLE;
    return true;
}
