/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef SZT_THERMOSTAT_H
#define SZT_THERMOSTAT_H
#include <stdbool.h>
#include <stdint.h>

/* Abstract policy only. These values must never be mapped directly to GPIO. */
typedef enum {
    SZT_FAULT = 0,
    SZT_HEAT = 1,
    SZT_SATISFIED = 2,
    SZT_IDLE = 3
} szt_demand;

/* Full hysteresis width in centidegrees. Thermorossi minimum is 200.
 * Startup inside the band remains idle until a threshold is reached.
 * Fault recovery requires an explicit reset by the caller.
 */
szt_demand szt_modulation_policy(szt_demand previous, bool enabled,
                               bool measurement_valid, int32_t temperature,
                               int32_t target, int32_t hysteresis);
#endif
