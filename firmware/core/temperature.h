/* SPDX-License-Identifier: GPL-3.0-only */
#ifndef SZT_TEMPERATURE_H
#define SZT_TEMPERATURE_H
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int32_t centi_c;
    int32_t offset_centi_c;
    uint32_t weight;
    uint64_t received_ms;
    bool valid;
} szt_sample;

/* Each entry represents one distinct, preconfigured sensor.
 * Returns false when no eligible reading exists or arguments are invalid.
 * All timestamps must use the same monotonic clock and boot epoch.
 * Output is unchanged on failure.
 */
bool szt_weighted_temperature(const szt_sample *samples, size_t count,
                              uint64_t now_ms, uint64_t max_age_ms,
                              int32_t *result);
#endif
