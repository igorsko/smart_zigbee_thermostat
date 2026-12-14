/* SPDX-License-Identifier: GPL-3.0-only */
#include "sensor_registry.h"

static bool valid_registry(const szt_registry *r)
{
    return r && r->count <= SZT_SENSOR_CAPACITY;
}

static size_t locate(const szt_registry *r, szt_sensor_id id)
{
    for (size_t i = 0; i < r->count; ++i)
        if (r->entries[i].id.ieee == id.ieee &&
            r->entries[i].id.endpoint == id.endpoint)
            return i;
    return r->count;
}

bool szt_registry_configure(szt_registry *r, szt_sensor_id id,
                            uint32_t weight, int32_t offset)
{
    if (!valid_registry(r) || id.ieee == 0 || id.ieee == UINT64_MAX ||
        id.endpoint < 1 || id.endpoint > 240 ||
        weight > 10000 || offset < -500 || offset > 500)
        return false;
    size_t i = locate(r, id);
    if (i == r->count) {
        if (r->count == SZT_SENSOR_CAPACITY)
            return false;
        r->entries[i] = (szt_sensor_entry){.id = id};
        ++r->count;
    }
    r->entries[i].sample.weight = weight;
    r->entries[i].sample.offset_centi_c = offset;
    return true;
}

bool szt_registry_remove(szt_registry *r, szt_sensor_id id)
{
    if (!valid_registry(r))
        return false;
    size_t i = locate(r, id);
    if (i == r->count)
        return false;
    --r->count;
    r->entries[i] = r->entries[r->count];
    r->entries[r->count] = (szt_sensor_entry){0};
    return true;
}

bool szt_registry_report(szt_registry *r, szt_sensor_id id,
                         int32_t centi_c, uint64_t received_ms, uint64_t now_ms)
{
    if (!valid_registry(r) || received_ms > now_ms)
        return false;
    size_t i = locate(r, id);
    if (i == r->count)
        return false;
    szt_sample *s = &r->entries[i].sample;
    if (received_ms < s->received_ms)
        return false;
    s->received_ms = received_ms;
    s->valid = centi_c >= -4000 && centi_c <= 8500;
    s->centi_c = centi_c;
    return s->valid;
}

void szt_registry_invalidate_all(szt_registry *r)
{
    if (!valid_registry(r))
        return;
    for (size_t i = 0; i < r->count; ++i) {
        r->entries[i].sample.valid = false;
        r->entries[i].sample.received_ms = 0;
    }
}

bool szt_registry_temperature(const szt_registry *r, uint64_t now_ms,
                              uint64_t max_age_ms, int32_t *result)
{
    if (!valid_registry(r))
        return false;
    szt_sample samples[SZT_SENSOR_CAPACITY];
    for (size_t i = 0; i < r->count; ++i)
        samples[i] = r->entries[i].sample;
    return szt_weighted_temperature(samples, r->count, now_ms, max_age_ms, result);
}
