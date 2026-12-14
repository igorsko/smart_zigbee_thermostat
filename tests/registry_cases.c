/* SPDX-License-Identifier: GPL-3.0-only */
#include "sensor_registry.h"
#include <assert.h>

int main(void)
{
    szt_registry r = {0};
    szt_sensor_id a = {1, 1}, b = {2, 1}, c = {1, 2};
    int32_t out = 123;
    assert(!szt_registry_temperature(&r, 100, 50, &out));
    assert(out == 123);
    assert(!szt_registry_report(&r, a, 2000, 100, 100));
    assert(!szt_registry_configure(&r, (szt_sensor_id){0, 1}, 1, 0));
    assert(!szt_registry_configure(&r, (szt_sensor_id){1, 0}, 1, 0));
    assert(!szt_registry_configure(&r, a, 10001, 0));
    assert(!szt_registry_configure(&r, a, 1, 501));
    assert(szt_registry_configure(&r, a, 3, 0));
    assert(szt_registry_configure(&r, b, 1, 0));
    assert(szt_registry_configure(&r, c, 0, 0));
    assert(szt_registry_configure(&r, a, 3, 0));
    assert(r.count == 3);
    assert(szt_registry_report(&r, a, 2200, 100, 100));
    assert(szt_registry_report(&r, b, 1800, 100, 100));
    assert(szt_registry_report(&r, c, 3000, 100, 100));
    assert(szt_registry_temperature(&r, 100, 50, &out) && out == 2100);
    assert(!szt_registry_report(&r, a, 1000, 99, 100));
    assert(!szt_registry_report(&r, a, 1000, 101, 100));
    assert(szt_registry_temperature(&r, 100, 50, &out) && out == 2100);
    assert(!szt_registry_report(&r, a, -32768, 110, 110));
    assert(!szt_registry_report(&r, a, 2200, 109, 110));
    assert(szt_registry_temperature(&r, 110, 50, &out) && out == 1800);
    assert(!szt_registry_temperature(&r, 151, 50, &out));
    assert(szt_registry_remove(&r, b));
    assert(!szt_registry_remove(&r, b));
    assert(szt_registry_report(&r, a, 2000, 200, 200));
    assert(szt_registry_configure(&r, a, 3, 25));
    assert(szt_registry_temperature(&r, 200, 50, &out) && out == 2025);
    szt_registry_invalidate_all(&r);
    assert(!szt_registry_temperature(&r, 0, 50, &out));
    assert(szt_registry_report(&r, a, 1900, 0, 0));
    assert(szt_registry_temperature(&r, 0, 50, &out) && out == 1925);
    for (uint64_t i = 3; i < 65; ++i)
        assert(szt_registry_configure(&r, (szt_sensor_id){i, 1}, 1, 0));
    assert(r.count == SZT_SENSOR_CAPACITY);
    assert(!szt_registry_configure(&r, (szt_sensor_id){65, 1}, 1, 0));
    assert(szt_registry_configure(&r, a, 1, 0));
    return 0;
}
