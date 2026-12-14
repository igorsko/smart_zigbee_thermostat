/* SPDX-License-Identifier: GPL-3.0-only */
#include "temperature.h"

bool szt_weighted_temperature(const szt_sample *samples, size_t count,
                              uint64_t now_ms, uint64_t max_age_ms,
                              int32_t *result)
{
    if (!samples || !result || count == 0 || count > 64 || max_age_ms == 0)
        return false;

    int64_t sum = 0;
    uint64_t weights = 0;
    for (size_t i = 0; i < count; ++i) {
        const szt_sample *s = &samples[i];
        if (!s->valid || !s->weight || s->weight > 10000 ||
            s->received_ms > now_ms || now_ms - s->received_ms > max_age_ms ||
            s->centi_c < -4000 || s->centi_c > 8500 ||
            s->offset_centi_c < -500 || s->offset_centi_c > 500)
            continue;
        int32_t corrected = s->centi_c + s->offset_centi_c;
        if (corrected < -4000 || corrected > 8500)
            continue;
        sum += (int64_t)corrected * s->weight;
        weights += s->weight;
    }
    if (!weights)
        return false;
    /* Round to nearest centidegree, ties away from zero. */
    int64_t half = (int64_t)weights / 2;
    *result = (int32_t)((sum >= 0 ? sum + half : sum - half) / (int64_t)weights);
    return true;
}
