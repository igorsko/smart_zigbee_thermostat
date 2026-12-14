/* SPDX-License-Identifier: GPL-3.0-only */
#include "controller.h"
#include <assert.h>

int main(void)
{
    szt_controller c;
    szt_sensor_id a = {1, 1}, b = {2, 1};
    assert(!szt_controller_init(&c, 2100, 199, 100));
    assert(szt_controller_tick(&c, 0).demand == SZT_FAULT);
    assert(szt_controller_init(&c, 2100, 200, 100));
    assert(!c.enabled);
    assert(szt_registry_configure(&c.sensors, a, 3, 0));
    assert(szt_registry_configure(&c.sensors, b, 1, 0));
    assert(szt_controller_tick(&c, 0).demand == SZT_IDLE);
    assert(szt_registry_report(&c.sensors, a, 1900, 0, 0));
    assert(szt_registry_report(&c.sensors, b, 2100, 0, 0));
    c.enabled = true;
    szt_snapshot s = szt_controller_tick(&c, 0);
    assert(s.temperature_valid && s.temperature == 1950 && s.demand == SZT_HEAT);
    assert(szt_registry_report(&c.sensors, a, 2300, 50, 50));
    assert(szt_registry_report(&c.sensors, b, 2100, 50, 50));
    assert(szt_controller_tick(&c, 50).demand == SZT_SATISFIED);
    assert(szt_registry_report(&c.sensors, a, 2100, 100, 100));
    assert(szt_controller_tick(&c, 100).demand == SZT_SATISFIED);
    /* One stale sensor does not invalidate a remaining fresh reading. */
    s = szt_controller_tick(&c, 151);
    assert(s.temperature_valid && s.temperature == 2100);
    s = szt_controller_tick(&c, 201);
    assert(!s.temperature_valid && s.demand == SZT_FAULT);
    assert(szt_registry_report(&c.sensors, a, 1900, 202, 202));
    assert(szt_controller_tick(&c, 202).demand == SZT_FAULT);
    assert(!szt_controller_acknowledge(&c, 202));
    c.enabled = false;
    assert(!szt_controller_acknowledge(&c, 303));
    assert(szt_controller_acknowledge(&c, 202));
    assert(szt_controller_tick(&c, 202).demand == SZT_IDLE);
    c.enabled = true;
    assert(szt_controller_tick(&c, 202).demand == SZT_HEAT);
    szt_registry_invalidate_all(&c.sensors);
    assert(szt_controller_tick(&c, 0).demand == SZT_FAULT);
    return 0;
}
