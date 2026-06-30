/*
 * safety_alarm.c
 *
 * Industrial Temperature Safety Kit - Alarm Module
 */

#include "safety_alarm.h"

/**
 * @brief  Initializes the LED (LD1 = PI1) as GPIO Output.
 *         Called once at startup since PI1 is not configured as GPIO in IOC.
 */
void SAFETY_Init(void)
{
    GPIO_InitTypeDef GPIO_InitStruct = {0};
    __HAL_RCC_GPIOI_CLK_ENABLE();
    GPIO_InitStruct.Pin   = LED_LD1_PIN;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(LED_LD1_PORT, &GPIO_InitStruct);
    HAL_GPIO_WritePin(LED_LD1_PORT, LED_LD1_PIN, GPIO_PIN_RESET);
}

/**
 * @brief  Evaluates the alarm level based on actual and predicted temperatures.
 * @param  actual_temp    Current temperature reading from HTS221
 * @param  predicted_temp Predicted next temperature from ML model
 * @retval AlarmLevel_t   ALARM_NORMAL, ALARM_WARNING, or ALARM_CRITICAL
 */
AlarmLevel_t SAFETY_EvaluateAlarm(float actual_temp, float predicted_temp)
{
    float error = fabsf(predicted_temp - actual_temp);

    /* Level 3: Actual temperature already critical */
    if (actual_temp > CRITICAL_THRESHOLD)
    {
        return ALARM_CRITICAL;
    }
    /* Level 2: Model predicts approaching danger OR anomaly detected */
    else if (predicted_temp > WARNING_THRESHOLD || error > ANOMALY_THRESHOLD)
    {
        return ALARM_WARNING;
    }
    /* Level 1: Everything normal */
    else
    {
        return ALARM_NORMAL;
    }
}

/**
 * @brief  Updates LED based on alarm level.
 *         NORMAL:   LED OFF
 *         WARNING:  LED TOGGLE (blink - call repeatedly for effect)
 *         CRITICAL: LED ON (solid)
 */
void SAFETY_UpdateLED(AlarmLevel_t level)
{
    switch (level)
    {
        case ALARM_NORMAL:
            HAL_GPIO_WritePin(LED_LD1_PORT, LED_LD1_PIN, GPIO_PIN_RESET);
            break;

        case ALARM_WARNING:
            HAL_GPIO_TogglePin(LED_LD1_PORT, LED_LD1_PIN);
            break;

        case ALARM_CRITICAL:
            HAL_GPIO_WritePin(LED_LD1_PORT, LED_LD1_PIN, GPIO_PIN_SET);
            break;
    }
}
