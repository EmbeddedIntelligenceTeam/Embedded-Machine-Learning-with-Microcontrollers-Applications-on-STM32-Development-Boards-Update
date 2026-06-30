/*
 * line_crossing.c
 *
 * Çizgi Geçiş Algılama implementasyonu
 */

#include "line_crossing.h"
#include <string.h>
#include <math.h>

/*
 * Sistemi başlatır
 */
void LC_Init(LC_State *state, uint8_t *bg_buffer, uint8_t *mask_buffer)
{
    state->background = bg_buffer;
    state->motion_mask = mask_buffer;
    state->prev_center_y = -1;
    state->bg_initialized = 0;
    state->frame_count = 0;
    state->crossing_detected = 0;
    state->direction = LC_DIR_NONE;

    state->bbox.x = 0;
    state->bbox.y = 0;
    state->bbox.w = 0;
    state->bbox.h = 0;
    state->bbox.center_x = 0;
    state->bbox.center_y = 0;
}

/*
 * Hareket algılama: mevcut kare ile arka plan arasındaki farkı hesaplar
 * ve eşikleme yaparak hareket maskesi oluşturur.
 */
uint32_t LC_DetectMotion(LC_State *state, uint8_t *current, uint16_t width, uint16_t height)
{
    uint32_t size = (uint32_t)width * height;
    uint32_t motion_count = 0;

    /* İlk karelerde arka planı oluştur */
    if (state->frame_count < LC_WARMUP_FRAMES)
    {
        if (state->frame_count == 0)
        {
            /* İlk kareyi doğrudan arka plan olarak kopyala */
            memcpy(state->background, current, size);
        }
        else
        {
            /* Sonraki kareleri arka plana karıştır */
            for (uint32_t i = 0; i < size; i++)
            {
                state->background[i] = (uint8_t)(
                    ((uint16_t)state->background[i] + (uint16_t)current[i]) / 2
                );
            }
        }
        state->frame_count++;
        state->bg_initialized = (state->frame_count >= LC_WARMUP_FRAMES) ? 1 : 0;
        memset(state->motion_mask, 0, size);
        return 0;
    }

    /* Arka plan hazır - hareket algıla */
    for (uint32_t i = 0; i < size; i++)
    {
        int16_t diff = (int16_t)current[i] - (int16_t)state->background[i];
        if (diff < 0) diff = -diff;

        if (diff > LC_MOTION_THRESHOLD)
        {
            state->motion_mask[i] = 255;
            motion_count++;
        }
        else
        {
            state->motion_mask[i] = 0;
        }
    }

    state->frame_count++;
    return motion_count;
}

/*
 * Hareket maskesinden bounding box hesaplar
 * Basit tarama: maskedeki beyaz piksellerin min/max x,y koordinatları
 */
int8_t LC_FindBoundingBox(LC_State *state, uint16_t width, uint16_t height)
{
    int16_t min_x = width;
    int16_t min_y = height;
    int16_t max_x = 0;
    int16_t max_y = 0;
    uint8_t found = 0;

    for (uint16_t y = 0; y < height; y++)
    {
        for (uint16_t x = 0; x < width; x++)
        {
            if (state->motion_mask[y * width + x] == 255)
            {
                if (x < min_x) min_x = x;
                if (x > max_x) max_x = x;
                if (y < min_y) min_y = y;
                if (y > max_y) max_y = y;
                found = 1;
            }
        }
    }

    if (!found)
        return -1;

    state->bbox.x = min_x;
    state->bbox.y = min_y;
    state->bbox.w = max_x - min_x + 1;
    state->bbox.h = max_y - min_y + 1;
    state->bbox.center_x = min_x + state->bbox.w / 2;
    state->bbox.center_y = min_y + state->bbox.h / 2;

    return 0;
}

/*
 * Çizgi geçişi kontrol eder.
 * Önceki merkez ile şu anki merkezin çizgiye göre konumunu karşılaştırır.
 */
uint8_t LC_CheckCrossing(LC_State *state)
{
    state->crossing_detected = 0;
    state->direction = LC_DIR_NONE;

    if (state->prev_center_y < 0)
    {
        /* İlk tespit - sadece konumu kaydet */
        state->prev_center_y = state->bbox.center_y;
        return 0;
    }

    /* Yukarıdan aşağı geçiş */
    if (state->prev_center_y < LC_LINE_Y_POSITION &&
        state->bbox.center_y >= LC_LINE_Y_POSITION)
    {
        state->crossing_detected = 1;
        state->direction = LC_DIR_DOWN;
    }
    /* Aşağıdan yukarı geçiş */
    else if (state->prev_center_y >= LC_LINE_Y_POSITION &&
             state->bbox.center_y < LC_LINE_Y_POSITION)
    {
        state->crossing_detected = 1;
        state->direction = LC_DIR_UP;
    }

    state->prev_center_y = state->bbox.center_y;
    return state->crossing_detected;
}

/*
 * Arka planı yavaşça günceller (exponential moving average)
 * Hareket olmayan piksellerde arka planı güncelleyerek
 * yavaş değişimlere (ışık vb.) uyum sağlar.
 */
void LC_UpdateBackground(LC_State *state, uint8_t *current, uint16_t width, uint16_t height)
{
    uint32_t size = (uint32_t)width * height;

    for (uint32_t i = 0; i < size; i++)
    {
        /* Sadece hareket olmayan pikselleri güncelle */
        if (state->motion_mask[i] == 0)
        {
            float bg = (float)state->background[i];
            float cur = (float)current[i];
            state->background[i] = (uint8_t)(bg * (1.0f - LC_BG_ALPHA) + cur * LC_BG_ALPHA);
        }
    }
}

/*
 * Bounding box bölgesinden görüntü kırpar
 */
void LC_CropRegion(uint8_t *src, uint16_t src_w, LC_BoundingBox *bbox, IMAGE_HandleTypeDef *dst)
{
    uint16_t dst_w = dst->width;
    uint16_t dst_h = dst->height;

    for (uint16_t dy = 0; dy < dst_h; dy++)
    {
        /* Kaynak koordinatı hesapla (basit nearest-neighbor ölçekleme) */
        uint16_t sy = bbox->y + (dy * bbox->h) / dst_h;

        for (uint16_t dx = 0; dx < dst_w; dx++)
        {
            uint16_t sx = bbox->x + (dx * bbox->w) / dst_w;
            dst->pData[dy * dst_w + dx] = src[sy * src_w + sx];
        }
    }
}
