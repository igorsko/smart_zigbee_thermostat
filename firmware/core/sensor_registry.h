/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef SZT_SENSOR_REGISTRY_H
#define SZT_SENSOR_REGISTRY_H
#include "temperature.h"

#define SZT_SENSOR_CAPACITY 64

typedef struct {
    uint64_t ieee;
    uint8_t endpoint;
} szt_sensor_id;

typedef struct {
    szt_sensor_id id;
    szt_sample sample;
} szt_sensor_entry;

typedef struct {
    size_t count;
    szt_sensor_entry entries[SZT_SENSOR_CAPACITY];
} szt_registry;

/* Single-owner object. Initialize to zero before use. IDs are unique. */
bool szt_registry_configure(szt_registry *r, szt_sensor_id id,
                            uint32_t weight, int32_t offset);
bool szt_registry_remove(szt_registry *r, szt_sensor_id id);
/* Reports from unknown sources, future timestamps and older reports are rejected.
 * An invalid measurement from a known source invalidates its current sample. */
bool szt_registry_report(szt_registry *r, szt_sensor_id id,
                         int32_t centi_c, uint64_t received_ms, uint64_t now_ms);
void szt_registry_invalidate_all(szt_registry *r);
bool szt_registry_temperature(const szt_registry *r, uint64_t now_ms,
                              uint64_t max_age_ms, int32_t *result);
#endif
