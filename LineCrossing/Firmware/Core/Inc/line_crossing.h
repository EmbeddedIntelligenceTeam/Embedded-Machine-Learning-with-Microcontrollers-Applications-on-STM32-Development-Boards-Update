/*
 * line_crossing.h
 *
 * Çizgi Geçiş Algılama - Arka plan çıkarma + hareket algılama + çizgi geçiş kontrolü
 */

#ifndef INC_LINE_CROSSING_H_
#define INC_LINE_CROSSING_H_

#ifdef __cplusplus
extern "C" {
#endif

#include <stdint.h>
#include "lib_image.h"

/* Yapılandırma parametreleri */
#define LC_LINE_Y_POSITION      120     /* Sabit çizgi Y pozisyonu (0-239 arasında, QVGA) */
#define LC_MOTION_THRESHOLD     30      /* Piksel farkı eşiği (0-255) */
#define LC_MIN_MOTION_PIXELS    200     /* Minimum hareket pikseli (gürültü filtresi) */
#define LC_BG_ALPHA             0.01f   /* Arka plan güncelleme katsayısı (0-1) */
#define LC_WARMUP_FRAMES        10      /* İlk kaç kare arka plan oluşturma */

/* Çizgi geçiş yönü */
typedef enum {
    LC_DIR_NONE = 0,
    LC_DIR_DOWN = 1,    /* Yukarıdan aşağı */
    LC_DIR_UP   = 2     /* Aşağıdan yukarı */
} LC_Direction;

/* Bounding box yapısı */
typedef struct {
    int16_t x;
    int16_t y;
    int16_t w;
    int16_t h;
    int16_t center_x;
    int16_t center_y;
} LC_BoundingBox;

/* Ana durum yapısı */
typedef struct {
    uint8_t *background;        /* Arka plan referans görüntüsü */
    uint8_t *motion_mask;       /* Hareket maskesi */
    int16_t prev_center_y;      /* Önceki merkez Y pozisyonu */
    uint8_t bg_initialized;     /* Arka plan hazır mı? */
    uint16_t frame_count;       /* Toplam kare sayısı */
    uint8_t crossing_detected;  /* Çizgi geçişi algılandı mı? */
    LC_Direction direction;     /* Geçiş yönü */
    LC_BoundingBox bbox;        /* Son bulunan bounding box */
} LC_State;

/**
 * @brief  Sistemi başlatır
 * @param  state: Durum yapısı
 * @param  bg_buffer: Arka plan buffer (width*height byte)
 * @param  mask_buffer: Hareket maskesi buffer (width*height byte)
 */
void LC_Init(LC_State *state, uint8_t *bg_buffer, uint8_t *mask_buffer);

/**
 * @brief  Hareket algılama (frame differencing)
 * @param  state: Durum yapısı
 * @param  current: Şu anki grayscale kare
 * @param  width: Görüntü genişliği
 * @param  height: Görüntü yüksekliği
 * @retval Hareket piksel sayısı (0 ise hareket yok)
 */
uint32_t LC_DetectMotion(LC_State *state, uint8_t *current, uint16_t width, uint16_t height);

/**
 * @brief  Hareket maskesinden bounding box hesaplar
 * @param  state: Durum yapısı
 * @param  width: Görüntü genişliği
 * @param  height: Görüntü yüksekliği
 * @retval 0: başarılı, -1: hareket bulunamadı
 */
int8_t LC_FindBoundingBox(LC_State *state, uint16_t width, uint16_t height);

/**
 * @brief  Çizgi geçişi kontrol eder
 * @param  state: Durum yapısı
 * @retval 1: çizgi geçildi, 0: geçilmedi
 */
uint8_t LC_CheckCrossing(LC_State *state);

/**
 * @brief  Arka planı günceller (exponential moving average)
 * @param  state: Durum yapısı
 * @param  current: Şu anki grayscale kare
 * @param  width: Görüntü genişliği
 * @param  height: Görüntü yüksekliği
 */
void LC_UpdateBackground(LC_State *state, uint8_t *current, uint16_t width, uint16_t height);

/**
 * @brief  Bounding box bölgesinden küçük grayscale görüntü kırpar
 * @param  src: Kaynak grayscale görüntü
 * @param  src_w: Kaynak genişlik
 * @param  bbox: Bounding box
 * @param  dst: Hedef IMAGE yapısı (kırpılmış bölge)
 */
void LC_CropRegion(uint8_t *src, uint16_t src_w, LC_BoundingBox *bbox, IMAGE_HandleTypeDef *dst);

#ifdef __cplusplus
}
#endif

#endif /* INC_LINE_CROSSING_H_ */
