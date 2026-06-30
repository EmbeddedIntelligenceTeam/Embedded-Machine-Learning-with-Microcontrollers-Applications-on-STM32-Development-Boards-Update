/*
 * lib_resize.h
 *
 * Bilinear interpolation resize for image preprocessing.
 * Resizes RGB565 camera input to smaller RGB888 output for CNN inference.
 */

#ifndef INC_LIB_RESIZE_H_
#define INC_LIB_RESIZE_H_

#ifdef __cplusplus
extern "C" {
#endif

#include "stm32f7xx_hal.h"
#include "lib_image.h"

/**
 * @brief  Resize RGB565 image to RGB888 using bilinear interpolation
 * @param  pSrc: Pointer to source image (RGB565 format)
 * @param  pDst: Pointer to destination buffer (RGB888 format, must be pre-allocated)
 * @param  outW: Output width
 * @param  outH: Output height
 * @retval None
 */
void LIB_RESIZE_Bilinear565to888(IMAGE_HandleTypeDef *pSrc, uint8_t *pDst, uint16_t outW, uint16_t outH);

/**
 * @brief  Resize RGB888 image to RGB888 using bilinear interpolation
 * @param  pSrc: Pointer to source data (RGB888)
 * @param  srcW: Source width
 * @param  srcH: Source height
 * @param  pDst: Pointer to destination buffer (RGB888)
 * @param  outW: Output width
 * @param  outH: Output height
 * @retval None
 */
void LIB_RESIZE_Bilinear888(uint8_t *pSrc, uint16_t srcW, uint16_t srcH,
                             uint8_t *pDst, uint16_t outW, uint16_t outH);

#ifdef __cplusplus
}
#endif

#endif /* INC_LIB_RESIZE_H_ */
