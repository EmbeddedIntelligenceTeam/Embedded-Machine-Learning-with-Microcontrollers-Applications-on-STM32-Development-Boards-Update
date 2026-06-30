/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Edge AI Line Crossing Detection
  *                   STM32F746 + OV5640 + sklearn2c DT Classifier
  ******************************************************************************
  * Bu dosya, HDR projesinin main.c dosyasından türetilmiştir.
  * Değişiklikler:
  *   - Arka plan çıkarma + hareket algılama eklendi
  *   - DT sınıflandırıcı person/not_person için kullanılıyor
  *   - Çizgi geçiş kontrolü eklendi
  *   - Serial port üzerinden uyarı mesajı gönderiliyor
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include "../../Drivers/BSP/STM32746G-Discovery/stm32746g_discovery_sdram.h"
#include "lib_image.h"
#include "lib_ov5640.h"
#include "lib_serial.h"
#include "lib_mpu.h"
#include "lib_rgb2gray.h"
#include "hdr_feature_extraction.h"
#include "dt_cls_inference.h"
#include "line_crossing.h"
#include <stdio.h>
#include <string.h>
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define IMG_WIDTH   320
#define IMG_HEIGHT  240

/* Kırpılmış bölge boyutu (Hu Moments hesaplaması için) */
#define ROI_SIZE    64
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

DCMI_HandleTypeDef hdcmi;

UART_HandleTypeDef huart1;

SDRAM_HandleTypeDef hsdram1;

/* USER CODE BEGIN PV */

/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
static void MX_GPIO_Init(void);
static void MX_DCMI_Init(void);
static void MX_FMC_Init(void);
static void MX_USART1_UART_Init(void);
/* USER CODE BEGIN PFP */
static void UART_Printf(const char *fmt, ...);
/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */

/* Kamera görüntü bufferları (SDRAM'da) */
__attribute__((section(".sdram_data"))) uint8_t pImage[640*480*2];           /* Ham VGA RGB565 */
__attribute__((section(".sdram_data"))) uint8_t pImageQVGA[IMG_WIDTH*IMG_HEIGHT*2]; /* QVGA RGB565 */
__attribute__((section(".sdram_data"))) uint8_t pImageGray[IMG_WIDTH*IMG_HEIGHT];   /* QVGA Grayscale */

/* Line Crossing bufferları (SDRAM'da) */
__attribute__((section(".sdram_data"))) uint8_t pBackground[IMG_WIDTH*IMG_HEIGHT];  /* Arka plan */
__attribute__((section(".sdram_data"))) uint8_t pMotionMask[IMG_WIDTH*IMG_HEIGHT];  /* Hareket maskesi */
__attribute__((section(".sdram_data"))) uint8_t pROI[ROI_SIZE*ROI_SIZE];           /* Kırpılmış bölge */

/* Yapılar */
IMAGE_HandleTypeDef imgVGA, imgQVGA, imgGray, imgROI;
HDR_FtrExtOutput features;
LC_State lcState;

/* DT sınıflandırıcı çıkışı */
#define SIZE_OUTPUT (NUM_CLASSES)
int32_t output[SIZE_OUTPUT];

/* UART printf buffer */
char uart_buf[256];

/* printf fonksiyonu UART üzerinden */
static void UART_Printf(const char *fmt, ...)
{
    va_list args;
    va_start(args, fmt);
    int len = vsnprintf(uart_buf, sizeof(uart_buf), fmt, args);
    va_end(args);
    if (len > 0)
    {
        HAL_UART_Transmit(&huart1, (uint8_t*)uart_buf, len, 100);
    }
}

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{
  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* Enable I-Cache---------------------------------------------------------*/
  SCB_EnableICache();

  /* Enable D-Cache---------------------------------------------------------*/
  SCB_EnableDCache();

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DCMI_Init();
  MX_FMC_Init();
  MX_USART1_UART_Init();
  /* USER CODE BEGIN 2 */
  LIB_MPU_Init();

  /* Görüntü yapılarını başlat */
  LIB_IMAGE_InitStruct(&imgVGA,  pImage,         IMAGE_RESOLUTION_VGA_HEIGHT, IMAGE_RESOLUTION_VGA_WIDTH, IMAGE_FORMAT_RGB565);
  LIB_IMAGE_InitStruct(&imgQVGA, pImageQVGA,     IMG_HEIGHT, IMG_WIDTH, IMAGE_FORMAT_RGB565);
  LIB_IMAGE_InitStruct(&imgGray, pImageGray,     IMG_HEIGHT, IMG_WIDTH, IMAGE_FORMAT_GRAYSCALE);
  LIB_IMAGE_InitStruct(&imgROI,  pROI,           ROI_SIZE,   ROI_SIZE,  IMAGE_FORMAT_GRAYSCALE);

  /* SDRAM ve kamera başlat */
  BSP_SDRAM_Init();
  LIB_OV5640_Init(OV5640_RESOLUTION_R640x480, OV5640_FORMAT_RGB565);

  /* Line Crossing sistemi başlat */
  LC_Init(&lcState, pBackground, pMotionMask);

  UART_Printf("\r\n=== Edge AI Line Crossing Detection ===\r\n");
  UART_Printf("Line Y Position: %d\r\n", LC_LINE_Y_POSITION);
  UART_Printf("Motion Threshold: %d\r\n", LC_MOTION_THRESHOLD);
  UART_Printf("Warming up background...\r\n");

  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */

    /* 1. Kare yakala */
    if (!LIB_OV5640_CaptureSnapshot(&imgVGA, 5000))
    {
        /* 2. VGA → QVGA yeniden boyutlandırma (basit 2x downscale) */
        /* Not: Eğer sliding window varsa onu kullanabilirsiniz,
         * veya kamerayı doğrudan QVGA modunda çalıştırabilirsiniz.
         * Burada basit bir yaklaşım kullanıyoruz. */

        /* VGA'dan QVGA'ya basit downscale (her 2. piksel) */
        for (uint16_t y = 0; y < IMG_HEIGHT; y++)
        {
            for (uint16_t x = 0; x < IMG_WIDTH; x++)
            {
                uint32_t src_idx = (y * 2) * IMAGE_RESOLUTION_VGA_WIDTH + (x * 2);
                uint32_t dst_idx = y * IMG_WIDTH + x;
                /* RGB565: 2 byte per pixel */
                pImageQVGA[dst_idx * 2]     = pImage[src_idx * 2];
                pImageQVGA[dst_idx * 2 + 1] = pImage[src_idx * 2 + 1];
            }
        }

        /* 3. RGB565 → Grayscale dönüşüm */
        LIB_RGB2GRAY_Convert565(&imgQVGA, &imgGray);

        /* 4. Hareket algılama */
        uint32_t motion_pixels = LC_DetectMotion(&lcState, pImageGray, IMG_WIDTH, IMG_HEIGHT);

        if (!lcState.bg_initialized)
        {
            /* Arka plan hala oluşturuluyor */
            if (lcState.frame_count == LC_WARMUP_FRAMES)
            {
                UART_Printf("Background ready! Monitoring...\r\n");
            }
            continue;
        }

        if (motion_pixels > LC_MIN_MOTION_PIXELS)
        {
            /* 5. Bounding box bul */
            if (LC_FindBoundingBox(&lcState, IMG_WIDTH, IMG_HEIGHT) == 0)
            {
                /* 6. Bölgeyi kırp ve ROI boyutuna ölçekle */
                LC_CropRegion(pImageGray, IMG_WIDTH, &lcState.bbox, &imgROI);

                /* 7. Hu Moments hesapla */
                hdr_calculate_moments(&imgROI, &features);
                hdr_calculate_hu_moments(&features);

                /* 8. DT sınıflandırma: person(1) / not_person(0) */
                dt_cls_predict((float*)&features.hu_moments, (int*)output);

                /* argmax bul */
                int predicted_class = 0;
                int max_val = output[0];
                for (int i = 1; i < SIZE_OUTPUT; i++)
                {
                    if (output[i] > max_val)
                    {
                        max_val = output[i];
                        predicted_class = i;
                    }
                }

                if (predicted_class == 1) /* PERSON algılandı */
                {
                    UART_Printf("PERSON detected at (%d, %d) size=(%d x %d)\r\n",
                        lcState.bbox.center_x, lcState.bbox.center_y,
                        lcState.bbox.w, lcState.bbox.h);

                    /* 9. Çizgi geçiş kontrolü */
                    if (LC_CheckCrossing(&lcState))
                    {
                        const char *dir = (lcState.direction == LC_DIR_DOWN) ? "DOWN" : "UP";
                        UART_Printf("*** LINE CROSSED! Direction: %s ***\r\n", dir);
                    }
                }
                else
                {
                    /* Kişi değil - prev_center_y sıfırla */
                    lcState.prev_center_y = -1;
                }
            }
        }
        else
        {
            /* Hareket yok - tracker sıfırla */
            lcState.prev_center_y = -1;
        }

        /* 10. Arka planı güncelle */
        LC_UpdateBackground(&lcState, pImageGray, IMG_WIDTH, IMG_HEIGHT);
    }
  }
  /* USER CODE END 3 */
}

/* ==================== Aşağıdaki fonksiyonlar HDR projesinden aynen kopyalanır ==================== */
/* SystemClock_Config, MX_GPIO_Init, MX_DCMI_Init, MX_FMC_Init,
 * MX_USART1_UART_Init, Error_Handler
 *
 * NOT: Bu fonksiyonları HDR projesinin main.c dosyasından
 * olduğu gibi kopyalamanız gerekir. CubeIDE bunları otomatik
 * oluşturur, burada sadece bir işaretleyici bırakıyoruz.
 */

/* ===== SystemClock_Config, MX_* fonksiyonları HDR projesinden kopyalanacak ===== */
