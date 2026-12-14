/* SPDX-License-Identifier: GPL-3.0-only */
#include "thermostat.h"

szt_demand szt_modulation_policy(szt_demand previous, bool enabled,
                               bool measurement_valid, int32_t temperature,
                               int32_t target, int32_t hysteresis)
{
    if (previous != SZT_FAULT && previous != SZT_HEAT &&
        previous != SZT_SATISFIED && previous != SZT_IDLE)
        return SZT_FAULT;
    if (previous == SZT_FAULT)
        return SZT_FAULT;
    if (!enabled)
        return SZT_IDLE;
    if (!measurement_valid || temperature < -4000 || temperature > 8500 ||
        target < 500 || target > 3500 || hysteresis < 200 || hysteresis > 1000)
        return SZT_FAULT;

    /* Doubling avoids asymmetry for odd hysteresis widths. All inputs bounded. */
    int32_t delta = 2 * (temperature - target);
    if (delta <= -hysteresis)
        return SZT_HEAT;
    if (delta >= hysteresis)
        return SZT_SATISFIED;
    return previous;
}
