/*
 * lib_resize.c
 *
 * Bilinear interpolation resize for image preprocessing.
 * Converts 640x480 RGB565 camera frames to 96x96 RGB888 for CNN inference.
 */

#include "lib_resize.h"

/**
 * @brief  Extract RGB888 components from RGB565 pixel
 * @param  byte_high: High byte of RGB565
 * @param  byte_low: Low byte of RGB565
 * @param  r: Pointer to red component output
 * @param  g: Pointer to green component output
 * @param  b: Pointer to blue component output
 */
static void RGB565_to_RGB888(uint8_t byte_high, uint8_t byte_low, uint8_t *r, uint8_t *g, uint8_t *b)
{
    /* RGB565 format (little-endian from DCMI):
     * byte_low:  GGGBBBBB
     * byte_high: RRRRRGGG
     */
    *r = (byte_high & 0xF8);               /* 5-bit R -> 8-bit */
    *g = ((byte_high & 0x07) << 5) | ((byte_low & 0xE0) >> 3);  /* 6-bit G -> 8-bit */
    *b = (byte_low & 0x1F) << 3;            /* 5-bit B -> 8-bit */
}

/**
 * @brief  Resize RGB565 image to RGB888 using bilinear interpolation
 * @param  pSrc: Pointer to source image structure (RGB565)
 * @param  pDst: Pointer to destination buffer (RGB888, size = outW*outH*3)
 * @param  outW: Output width (e.g., 96)
 * @param  outH: Output height (e.g., 96)
 */
void LIB_RESIZE_Bilinear565to888(IMAGE_HandleTypeDef *pSrc, uint8_t *pDst, uint16_t outW, uint16_t outH)
{
    uint16_t srcW = pSrc->width;
    uint16_t srcH = pSrc->height;
    uint8_t *srcData = pSrc->pData;

    /* Scale factors (fixed-point 16.16) */
    uint32_t x_ratio = ((uint32_t)(srcW - 1) << 16) / outW;
    uint32_t y_ratio = ((uint32_t)(srcH - 1) << 16) / outH;

    uint32_t dstIdx = 0;

    for (uint16_t row = 0; row < outH; row++)
    {
        uint32_t y_fp = (uint32_t)row * y_ratio;
        uint16_t y0 = (uint16_t)(y_fp >> 16);
        uint16_t y1 = y0 + 1;
        if (y1 >= srcH) y1 = srcH - 1;
        uint16_t y_frac = (y_fp >> 8) & 0xFF;  /* 8-bit fractional part */

        for (uint16_t col = 0; col < outW; col++)
        {
            uint32_t x_fp = (uint32_t)col * x_ratio;
            uint16_t x0 = (uint16_t)(x_fp >> 16);
            uint16_t x1 = x0 + 1;
            if (x1 >= srcW) x1 = srcW - 1;
            uint16_t x_frac = (x_fp >> 8) & 0xFF;  /* 8-bit fractional part */

            /* Get 4 neighboring pixels from RGB565 source */
            uint8_t r00, g00, b00, r01, g01, b01, r10, g10, b10, r11, g11, b11;
            uint32_t idx;

            /* Top-left (x0, y0) */
            idx = (y0 * srcW + x0) * 2;
            RGB565_to_RGB888(srcData[idx + 1], srcData[idx], &r00, &g00, &b00);

            /* Top-right (x1, y0) */
            idx = (y0 * srcW + x1) * 2;
            RGB565_to_RGB888(srcData[idx + 1], srcData[idx], &r01, &g01, &b01);

            /* Bottom-left (x0, y1) */
            idx = (y1 * srcW + x0) * 2;
            RGB565_to_RGB888(srcData[idx + 1], srcData[idx], &r10, &g10, &b10);

            /* Bottom-right (x1, y1) */
            idx = (y1 * srcW + x1) * 2;
            RGB565_to_RGB888(srcData[idx + 1], srcData[idx], &r11, &g11, &b11);

            /* Bilinear interpolation using 8-bit fixed-point arithmetic */
            uint16_t inv_x = 256 - x_frac;
            uint16_t inv_y = 256 - y_frac;

            uint8_t r = (uint8_t)(((r00 * inv_x + r01 * x_frac) * inv_y +
                                    (r10 * inv_x + r11 * x_frac) * y_frac) >> 16);
            uint8_t g = (uint8_t)(((g00 * inv_x + g01 * x_frac) * inv_y +
                                    (g10 * inv_x + g11 * x_frac) * y_frac) >> 16);
            uint8_t b = (uint8_t)(((b00 * inv_x + b01 * x_frac) * inv_y +
                                    (b10 * inv_x + b11 * x_frac) * y_frac) >> 16);

            /* Write RGB888 output */
            pDst[dstIdx++] = r;
            pDst[dstIdx++] = g;
            pDst[dstIdx++] = b;
        }
    }
}

/**
 * @brief  Resize RGB888 image to RGB888 using bilinear interpolation
 * @param  pSrc: Pointer to source data (RGB888)
 * @param  srcW: Source width
 * @param  srcH: Source height
 * @param  pDst: Pointer to destination buffer (RGB888, size = outW*outH*3)
 * @param  outW: Output width
 * @param  outH: Output height
 */
void LIB_RESIZE_Bilinear888(uint8_t *pSrc, uint16_t srcW, uint16_t srcH,
                             uint8_t *pDst, uint16_t outW, uint16_t outH)
{
    uint32_t x_ratio = ((uint32_t)(srcW - 1) << 16) / outW;
    uint32_t y_ratio = ((uint32_t)(srcH - 1) << 16) / outH;

    uint32_t dstIdx = 0;

    for (uint16_t row = 0; row < outH; row++)
    {
        uint32_t y_fp = (uint32_t)row * y_ratio;
        uint16_t y0 = (uint16_t)(y_fp >> 16);
        uint16_t y1 = y0 + 1;
        if (y1 >= srcH) y1 = srcH - 1;
        uint16_t y_frac = (y_fp >> 8) & 0xFF;

        for (uint16_t col = 0; col < outW; col++)
        {
            uint32_t x_fp = (uint32_t)col * x_ratio;
            uint16_t x0 = (uint16_t)(x_fp >> 16);
            uint16_t x1 = x0 + 1;
            if (x1 >= srcW) x1 = srcW - 1;
            uint16_t x_frac = (x_fp >> 8) & 0xFF;

            uint16_t inv_x = 256 - x_frac;
            uint16_t inv_y = 256 - y_frac;

            for (uint8_t ch = 0; ch < 3; ch++)
            {
                uint8_t p00 = pSrc[(y0 * srcW + x0) * 3 + ch];
                uint8_t p01 = pSrc[(y0 * srcW + x1) * 3 + ch];
                uint8_t p10 = pSrc[(y1 * srcW + x0) * 3 + ch];
                uint8_t p11 = pSrc[(y1 * srcW + x1) * 3 + ch];

                pDst[dstIdx++] = (uint8_t)(((p00 * inv_x + p01 * x_frac) * inv_y +
                                             (p10 * inv_x + p11 * x_frac) * y_frac) >> 16);
            }
        }
    }
}
