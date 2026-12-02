/**
 * STM32F103C8: TIM1/3 motors; TIM2 CH1 and TIM4 CH2-4 MeArm PWM.
 */
#include "main.h"
#include "tim.h"
#include "iwdg.h"
#include "robot.h"

TIM_HandleTypeDef htim1, htim2, htim3, htim4;
IWDG_HandleTypeDef hiwdg;
static uint8_t board_ready;
volatile uint32_t g_reset_flags;
volatile uint32_t g_loop_heartbeat;
volatile uint32_t g_fault_tag;

void _init(void) {}
void _fini(void) {}


void HAL_MspInit(void)
{
    __HAL_RCC_AFIO_CLK_ENABLE();
    __HAL_RCC_PWR_CLK_ENABLE();
    
    __HAL_AFIO_REMAP_SWJ_NOJTAG();
}


static void clock_init(void)
{
    RCC_OscInitTypeDef osc = {0};
    RCC_ClkInitTypeDef clk = {0};
    osc.OscillatorType = RCC_OSCILLATORTYPE_HSI | RCC_OSCILLATORTYPE_LSI;
    osc.HSIState = RCC_HSI_ON;
    osc.HSICalibrationValue = RCC_HSICALIBRATION_DEFAULT;
    osc.LSIState = RCC_LSI_ON;
    osc.PLL.PLLState = RCC_PLL_ON;
    osc.PLL.PLLSource = RCC_PLLSOURCE_HSI_DIV2;
    osc.PLL.PLLMUL = RCC_PLL_MUL16;
    if (HAL_RCC_OscConfig(&osc) != HAL_OK) Error_Handler();
    clk.ClockType = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK |
                    RCC_CLOCKTYPE_PCLK1 | RCC_CLOCKTYPE_PCLK2;
    clk.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
    clk.AHBCLKDivider = RCC_SYSCLK_DIV1;
    clk.APB1CLKDivider = RCC_HCLK_DIV2;
    clk.APB2CLKDivider = RCC_HCLK_DIV1;
    if (HAL_RCC_ClockConfig(&clk, FLASH_LATENCY_2) != HAL_OK) Error_Handler();
}


static void gpio_init(void)
{
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOB_CLK_ENABLE();
    __HAL_RCC_GPIOC_CLK_ENABLE();
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_RESET);
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_3|GPIO_PIN_4|GPIO_PIN_5, GPIO_PIN_SET);
    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_OUTPUT_PP; g.Speed = GPIO_SPEED_FREQ_HIGH;
    g.Pin = GPIO_PIN_3|GPIO_PIN_4|GPIO_PIN_5|GPIO_PIN_12;
    HAL_GPIO_Init(GPIOB, &g);
    g.Pin = GPIO_PIN_6; g.Mode = GPIO_MODE_INPUT; g.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOB, &g);
    
    g.Mode = GPIO_MODE_INPUT; g.Pull = GPIO_PULLDOWN;
    g.Pin = GPIO_PIN_0|GPIO_PIN_6|GPIO_PIN_7|GPIO_PIN_8|GPIO_PIN_9|GPIO_PIN_10|GPIO_PIN_11;
    HAL_GPIO_Init(GPIOA, &g);
    g.Pin = GPIO_PIN_0|GPIO_PIN_1|GPIO_PIN_7|GPIO_PIN_8|GPIO_PIN_9; HAL_GPIO_Init(GPIOB, &g);
    
    HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);
    g.Pin = GPIO_PIN_13; g.Mode = GPIO_MODE_OUTPUT_PP; g.Pull = GPIO_NOPULL;
    g.Speed = GPIO_SPEED_FREQ_LOW; HAL_GPIO_Init(GPIOC, &g);
}


static void timer_init(void)
{
    __HAL_RCC_TIM2_CLK_ENABLE();
    __HAL_RCC_TIM1_CLK_ENABLE();
    __HAL_RCC_TIM3_CLK_ENABLE();
    __HAL_RCC_TIM4_CLK_ENABLE();
    
    htim2.Instance = TIM2;
    htim2.Init.Prescaler = 63; htim2.Init.Period = 19999;
    htim2.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim2.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    if (HAL_TIM_PWM_Init(&htim2) != HAL_OK) Error_Handler();
    TIM_ClockConfigTypeDef source = {0};
    source.ClockSource = TIM_CLOCKSOURCE_INTERNAL;
    if (HAL_TIM_ConfigClockSource(&htim2, &source) != HAL_OK) Error_Handler();
    
    htim1.Instance = TIM1;
    htim1.Init.Prescaler = 63; htim1.Init.Period = 999;
    htim1.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim1.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    htim1.Init.RepetitionCounter = 0;
    if (HAL_TIM_PWM_Init(&htim1) != HAL_OK) Error_Handler();
    htim3.Instance = TIM3;
    htim3.Init.Prescaler = 63; htim3.Init.Period = 999;
    htim3.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim3.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    if (HAL_TIM_PWM_Init(&htim3) != HAL_OK) Error_Handler();
    
    htim4.Instance = TIM4;
    htim4.Init.Prescaler = 63; htim4.Init.Period = 19999;
    htim4.Init.CounterMode = TIM_COUNTERMODE_UP;
    htim4.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    if (HAL_TIM_PWM_Init(&htim4) != HAL_OK) Error_Handler();
    TIM_OC_InitTypeDef pwm = {0};
    pwm.OCMode = TIM_OCMODE_PWM1; pwm.Pulse = 0;
    pwm.OCPolarity = TIM_OCPOLARITY_HIGH; pwm.OCFastMode = TIM_OCFAST_DISABLE;
    const uint32_t channels[] = {TIM_CHANNEL_1,TIM_CHANNEL_2,TIM_CHANNEL_3,TIM_CHANNEL_4};
    for (unsigned i=0; i<4; ++i) {
        if (HAL_TIM_PWM_ConfigChannel(&htim3, &pwm, channels[i]) != HAL_OK) Error_Handler();
        if (HAL_TIM_PWM_ConfigChannel(&htim1, &pwm, channels[i]) != HAL_OK) Error_Handler();
    }
    if (HAL_TIM_PWM_ConfigChannel(&htim4, &pwm, TIM_CHANNEL_2) != HAL_OK) Error_Handler();
    if (HAL_TIM_PWM_ConfigChannel(&htim4, &pwm, TIM_CHANNEL_3) != HAL_OK) Error_Handler();
    if (HAL_TIM_PWM_ConfigChannel(&htim4, &pwm, TIM_CHANNEL_4) != HAL_OK) Error_Handler();
    if (HAL_TIM_PWM_ConfigChannel(&htim2, &pwm, TIM_CHANNEL_1) != HAL_OK) Error_Handler();
    
    GPIO_InitTypeDef g = {0};
    g.Mode = GPIO_MODE_AF_PP; g.Speed = GPIO_SPEED_FREQ_HIGH;
    g.Pin = GPIO_PIN_0|GPIO_PIN_6|GPIO_PIN_7|GPIO_PIN_8|GPIO_PIN_9|GPIO_PIN_10|GPIO_PIN_11;
    HAL_GPIO_Init(GPIOA,&g);
    g.Pin = GPIO_PIN_0|GPIO_PIN_1|GPIO_PIN_7|GPIO_PIN_8|GPIO_PIN_9; HAL_GPIO_Init(GPIOB,&g);
    board_ready = 1;
}


static void watchdog_init(void)
{
    hiwdg.Instance = IWDG;
    hiwdg.Init.Prescaler = IWDG_PRESCALER_64;
    hiwdg.Init.Reload = 624;
    if (HAL_IWDG_Init(&hiwdg) != HAL_OK) Error_Handler();
}

int main(void)
{
    
    g_reset_flags = RCC->CSR;
    __HAL_RCC_CLEAR_RESET_FLAGS();
    HAL_Init(); 
    watchdog_init(); 
    clock_init();    
    gpio_init();     
    timer_init();    
    Robot_Init(); 
    while (1) {
        Robot_Task(); 
        ++g_loop_heartbeat; 
        uint32_t tick = HAL_GetTick();
        
        uint8_t led_on = g_robot_status.armed ? 1 :
                         (uint8_t)((tick / (g_robot_status.connected ? 500u : 100u)) & 1u);
        HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, led_on ? GPIO_PIN_RESET : GPIO_PIN_SET);
        
        if (HAL_IWDG_Refresh(&hiwdg) != HAL_OK) Error_Handler();
    }
}


void SysTick_Handler(void) { HAL_IncTick(); }
void Error_Handler(void)
{
    if (g_fault_tag == 0u) g_fault_tag = 1u; 
    if (board_ready) Robot_Stop();
    __disable_irq();
    while (1) {}
}
void HardFault_Handler(void) { g_fault_tag = 3u; Error_Handler(); }
void MemManage_Handler(void) { g_fault_tag = 4u; Error_Handler(); }
void BusFault_Handler(void) { g_fault_tag = 5u; Error_Handler(); }
void UsageFault_Handler(void) { g_fault_tag = 6u; Error_Handler(); }
void NMI_Handler(void) { g_fault_tag = 7u; Error_Handler(); }
