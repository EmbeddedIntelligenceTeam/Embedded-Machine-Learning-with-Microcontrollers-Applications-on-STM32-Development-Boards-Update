################################################################################
# Automatically-generated file. Do not edit!
# Toolchain: GNU Tools for STM32 (13.3.rel1)
################################################################################

# Add inputs and outputs from these tool invocations to the build variables 
C_SRCS += \
../Core/Src/hts221.c \
../Core/Src/hts221_reg.c \
../Core/Src/lib_hts221.c \
../Core/Src/lib_serial.c \
../Core/Src/linear_reg_config.c \
../Core/Src/linear_reg_inference.c \
../Core/Src/main.c \
../Core/Src/safety_alarm.c \
../Core/Src/stm32f7xx_hal_msp.c \
../Core/Src/stm32f7xx_it.c \
../Core/Src/syscalls.c \
../Core/Src/sysmem.c \
../Core/Src/system_stm32f7xx.c 

OBJS += \
./Core/Src/hts221.o \
./Core/Src/hts221_reg.o \
./Core/Src/lib_hts221.o \
./Core/Src/lib_serial.o \
./Core/Src/linear_reg_config.o \
./Core/Src/linear_reg_inference.o \
./Core/Src/main.o \
./Core/Src/safety_alarm.o \
./Core/Src/stm32f7xx_hal_msp.o \
./Core/Src/stm32f7xx_it.o \
./Core/Src/syscalls.o \
./Core/Src/sysmem.o \
./Core/Src/system_stm32f7xx.o 

C_DEPS += \
./Core/Src/hts221.d \
./Core/Src/hts221_reg.d \
./Core/Src/lib_hts221.d \
./Core/Src/lib_serial.d \
./Core/Src/linear_reg_config.d \
./Core/Src/linear_reg_inference.d \
./Core/Src/main.d \
./Core/Src/safety_alarm.d \
./Core/Src/stm32f7xx_hal_msp.d \
./Core/Src/stm32f7xx_it.d \
./Core/Src/syscalls.d \
./Core/Src/sysmem.d \
./Core/Src/system_stm32f7xx.d 


# Each subdirectory must supply rules for building sources it contributes
Core/Src/%.o Core/Src/%.su Core/Src/%.cyclo: ../Core/Src/%.c Core/Src/subdir.mk
	arm-none-eabi-gcc "$<" -mcpu=cortex-m7 -std=gnu11 -g3 -DDEBUG -DUSE_HAL_DRIVER -DSTM32F746xx -c -I../Core/Inc -I../Drivers/STM32F7xx_HAL_Driver/Inc -I../Drivers/STM32F7xx_HAL_Driver/Inc/Legacy -I../Drivers/CMSIS/Device/ST/STM32F7xx/Include -I../Drivers/CMSIS/Include -O0 -ffunction-sections -fdata-sections -Wall -fstack-usage -fcyclomatic-complexity -MMD -MP -MF"$(@:%.o=%.d)" -MT"$@" --specs=nano.specs -mfpu=fpv5-sp-d16 -mfloat-abi=hard -mthumb -o "$@"

clean: clean-Core-2f-Src

clean-Core-2f-Src:
	-$(RM) ./Core/Src/hts221.cyclo ./Core/Src/hts221.d ./Core/Src/hts221.o ./Core/Src/hts221.su ./Core/Src/hts221_reg.cyclo ./Core/Src/hts221_reg.d ./Core/Src/hts221_reg.o ./Core/Src/hts221_reg.su ./Core/Src/lib_hts221.cyclo ./Core/Src/lib_hts221.d ./Core/Src/lib_hts221.o ./Core/Src/lib_hts221.su ./Core/Src/lib_serial.cyclo ./Core/Src/lib_serial.d ./Core/Src/lib_serial.o ./Core/Src/lib_serial.su ./Core/Src/linear_reg_config.cyclo ./Core/Src/linear_reg_config.d ./Core/Src/linear_reg_config.o ./Core/Src/linear_reg_config.su ./Core/Src/linear_reg_inference.cyclo ./Core/Src/linear_reg_inference.d ./Core/Src/linear_reg_inference.o ./Core/Src/linear_reg_inference.su ./Core/Src/main.cyclo ./Core/Src/main.d ./Core/Src/main.o ./Core/Src/main.su ./Core/Src/safety_alarm.cyclo ./Core/Src/safety_alarm.d ./Core/Src/safety_alarm.o ./Core/Src/safety_alarm.su ./Core/Src/stm32f7xx_hal_msp.cyclo ./Core/Src/stm32f7xx_hal_msp.d ./Core/Src/stm32f7xx_hal_msp.o ./Core/Src/stm32f7xx_hal_msp.su ./Core/Src/stm32f7xx_it.cyclo ./Core/Src/stm32f7xx_it.d ./Core/Src/stm32f7xx_it.o ./Core/Src/stm32f7xx_it.su ./Core/Src/syscalls.cyclo ./Core/Src/syscalls.d ./Core/Src/syscalls.o ./Core/Src/syscalls.su ./Core/Src/sysmem.cyclo ./Core/Src/sysmem.d ./Core/Src/sysmem.o ./Core/Src/sysmem.su ./Core/Src/system_stm32f7xx.cyclo ./Core/Src/system_stm32f7xx.d ./Core/Src/system_stm32f7xx.o ./Core/Src/system_stm32f7xx.su

.PHONY: clean-Core-2f-Src

