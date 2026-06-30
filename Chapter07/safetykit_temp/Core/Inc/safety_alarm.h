/*
 * safety_alarm.h
 *
 * Industrial Temperature Safety Kit - Alarm Module
 * Uses LD1 (PI1) on STM32F746G-DISCO with different patterns
 */

#ifndef INC_SAFETY_ALARM_H_
#define INC_SAFETY_ALARM_H_

#include "stm32f7xx_hal.h"
#include <math.h>

/* Alarm Levels */
typedef enum {
    ALARM_NORMAL   = 0,  /* LED OFF        - Everything OK */
    ALARM_WARNING  = 1,  /* LED BLINK      - Anomaly or approaching threshold */
    ALARM_CRITICAL = 2   /* LED ON (solid) - Temperature exceeded critical limit */
} AlarmLevel_t;

/* Threshold Configuration (degrees Celsius) */
#define CRITICAL_THRESHOLD    40.0f   /* Actual temp above this = CRITICAL */
#define WARNING_THRESHOLD     35.0f   /* Predicted temp above this = WARNING */
#define ANOMALY_THRESHOLD      2.0f   /* |predicted - actual| above this = WARNING */

/* LD1 on STM32F746G-DISCO = PI1 */
#define LED_LD1_PORT          GPIOI
#define LED_LD1_PIN           GPIO_PIN_1

/* Function prototypes */
void SAFETY_Init(void);
AlarmLevel_t SAFETY_EvaluateAlarm(float actual_temp, float predicted_temp);
void SAFETY_UpdateLED(AlarmLevel_t level);

#endif /* INC_SAFETY_ALARM_H_ */
