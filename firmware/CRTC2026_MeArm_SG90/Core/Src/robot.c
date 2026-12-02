/**
 * PS2 polling, chassis control and MeArm dispatch; see arm.c and README.md.
 */
#include "robot.h"
#include "arm.h"
#include "tim.h"
#include <stdint.h>


typedef struct {
    uint32_t channel;
    int8_t polarity;
} Motor;
static const Motor motors[4] = {
    {TIM_CHANNEL_1, 1}, 
    {TIM_CHANNEL_2, 1}, 
    {TIM_CHANNEL_3, 1}, 
    {TIM_CHANNEL_4, 1}  
};

static int16_t applied[4];
static uint8_t reversal_wait[4];

static uint8_t armed, healthy_frames;

static uint8_t drive_rearm_needed;

static uint16_t previous_buttons;
static uint32_t last_poll, last_config;
volatile RobotStatus g_robot_status = {.servo_us = SHOVEL_INITIAL_US};



enum {
    SELECT = 1u << 0, START = 1u << 3,
    UP = 1u << 4, RIGHT = 1u << 5, DOWN = 1u << 6, LEFT = 1u << 7,
    L2 = 1u << 8, R2 = 1u << 9, L1 = 1u << 10, R1 = 1u << 11,
    TRIANGLE = 1u << 12, CIRCLE = 1u << 13,
    CROSS = 1u << 14, SQUARE = 1u << 15
};
typedef struct {
    uint16_t buttons;
    uint8_t lx, ly, rx, ry;
} Pad;


static void delay_us(uint16_t us)
{
    uint16_t start = (uint16_t)__HAL_TIM_GET_COUNTER(&htim2);
    
    uint32_t guard = 100000u;
    while (((uint32_t)__HAL_TIM_GET_COUNTER(&htim2) + 20000u - start) % 20000u < us) {
        if (--guard == 0u) {
            g_fault_tag = 2u; 
            Error_Handler();
        }
    }
}
static void ps2_clk(GPIO_PinState s) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_4, s); }
static void ps2_cmd(GPIO_PinState s) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_5, s); }
static void ps2_att(GPIO_PinState s) { HAL_GPIO_WritePin(GPIOB, GPIO_PIN_3, s); }


static uint8_t ps2_byte(uint8_t tx)
{
    uint8_t rx = 0;
    for (uint8_t bit = 0; bit < 8; ++bit) {
        ps2_cmd((tx & (1u << bit)) ? GPIO_PIN_SET : GPIO_PIN_RESET);
        ps2_clk(GPIO_PIN_RESET);
        delay_us(16);
        if (HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_6) == GPIO_PIN_SET)
            rx |= (uint8_t)(1u << bit);
        ps2_clk(GPIO_PIN_SET);
        delay_us(16);
    }
    ps2_cmd(GPIO_PIN_SET);
    delay_us(20);  
    return rx;
}

static void ps2_packet(const uint8_t *tx, uint8_t *rx, uint8_t count)
{
    ps2_clk(GPIO_PIN_SET);
    ps2_att(GPIO_PIN_RESET);
    delay_us(20);
    for (uint8_t i = 0; i < count; ++i) {
        uint8_t v = ps2_byte(tx[i]);
        if (rx) rx[i] = v;
    }
    ps2_att(GPIO_PIN_SET);
    delay_us(30);
}


static void ps2_configure(void)
{
    const uint8_t poll[]  = {1,0x42,0,0,0,0,0,0,0};
    const uint8_t enter[] = {1,0x43,0,1,0,0,0,0,0};
    const uint8_t mode[]  = {1,0x44,0,1,0,0,0,0,0};
    const uint8_t leave[] = {1,0x43,0,0,0x5A,0x5A,0x5A,0x5A,0x5A};
    ps2_packet(poll, 0, sizeof poll); HAL_Delay(10);
    ps2_packet(enter, 0, sizeof enter); HAL_Delay(10);
    ps2_packet(mode, 0, sizeof mode); HAL_Delay(10);
    ps2_packet(leave, 0, sizeof leave); HAL_Delay(10);
}


static uint8_t ps2_read(Pad *p)
{
    uint8_t rx[21];
    ps2_clk(GPIO_PIN_SET);
    ps2_att(GPIO_PIN_RESET);
    delay_us(20);
    rx[0] = ps2_byte(1);
    rx[1] = ps2_byte(0x42);
    rx[2] = ps2_byte(0);
    g_robot_status.ps2_mode = rx[1];
    uint8_t count = (rx[1] == 0x79) ? 21 : ((rx[1] == 0x73 || rx[1] == 0x53) ? 9 : 5);
    for (uint8_t i = 3; i < count; ++i) rx[i] = ps2_byte(0);
    ps2_att(GPIO_PIN_SET);
    delay_us(30);
    if (rx[0] != 0xFF || rx[2] != 0x5A ||
        (rx[1] != 0x73 && rx[1] != 0x79)) return 0;
    
    p->buttons = (uint16_t)~((uint16_t)rx[3] | ((uint16_t)rx[4] << 8));
    
    p->rx = rx[5]; p->ry = rx[6]; p->lx = rx[7]; p->ly = rx[8];
    return 1;
}


static void motor_write(uint8_t index, int16_t value)
{
    const Motor *m = &motors[index];
    int32_t v = (int32_t)value * m->polarity;
    
    __HAL_TIM_SET_COMPARE(&htim3, m->channel, 0);
    __HAL_TIM_SET_COMPARE(&htim1, m->channel, 0);
    uint8_t forward = v > 0;
    if (v < 0) v = -v;
    if (v > 1000) v = 1000;
    
    uint32_t duty = (uint32_t)v * (__HAL_TIM_GET_AUTORELOAD(&htim3) + 1u) / 1000u;
    if (forward) __HAL_TIM_SET_COMPARE(&htim3, m->channel, duty);
    else __HAL_TIM_SET_COMPARE(&htim1, m->channel, duty);
}


void Robot_Stop(void)
{
    Arm_Stop();
    armed = 0;
    
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_RESET);
    healthy_frames = 0;
    drive_rearm_needed = 0;
    g_robot_status.armed = 0;
    g_robot_status.shovel_state = SHOVEL_IDLE;
    g_robot_status.taught_mask = 0;
    for (uint8_t i = 0; i < 4; ++i) {
        applied[i] = 0; reversal_wait[i] = 0; motor_write(i, 0);
    }
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_2, 0);
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_3, 0);
    __HAL_TIM_SET_COMPARE(&htim4, TIM_CHANNEL_4, 0);
}


static int16_t axis(uint8_t raw)
{
    int32_t v = (int32_t)raw - 128;
    int32_t a = (v < 0) ? -v : v;
    if (a <= ROBOT_DEADZONE) return 0;
    int32_t span = (v < 0 ? 128 : 127) - ROBOT_DEADZONE;
    int32_t result = (a - ROBOT_DEADZONE) * 1000 / span;
    return (int16_t)(v < 0 ? -result : result);
}

static int16_t approach(int16_t from, int16_t to, int16_t step)
{
    if (to > from + step) return from + step;
    if (to < from - step) return from - step;
    return to;
}


static void drive(int16_t x, int16_t y, int16_t z, int16_t limit)
{
    
    x = -x;
    int32_t v[4] = {y+x+z, y-x-z, y-x+z, y+x-z};
    
    int32_t max = 1000;
    for (uint8_t i = 0; i < 4; ++i) {
        int32_t a = v[i] < 0 ? -v[i] : v[i];
        if (a > max) max = a;
    }
    for (uint8_t i = 0; i < 4; ++i) {
        int16_t target = (int16_t)(v[i] * limit / max);
        
        if ((applied[i] > 0 && target < 0) || (applied[i] < 0 && target > 0)) {
            target = 0; reversal_wait[i] = 2;
        }
        if (applied[i] == 0 && reversal_wait[i]) {
            --reversal_wait[i]; target = 0;
        }
        applied[i] = approach(applied[i], target, 40);
        motor_write(i, applied[i]);
    }
}



void Robot_Init(void)
{
    armed = 0; previous_buttons = 0;
    ps2_att(GPIO_PIN_SET); ps2_clk(GPIO_PIN_SET); ps2_cmd(GPIO_PIN_SET);
    Robot_Stop();
    if (HAL_TIM_PWM_Start(&htim2, TIM_CHANNEL_1) != HAL_OK) Error_Handler();
    for (uint8_t i = 0; i < 4; ++i) {
        if (HAL_TIM_PWM_Start(&htim3, motors[i].channel) != HAL_OK) Error_Handler();
        if (HAL_TIM_PWM_Start(&htim1, motors[i].channel) != HAL_OK) Error_Handler();
    }
    if (HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_2) != HAL_OK) Error_Handler();
    if (HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_3) != HAL_OK) Error_Handler();
    if (HAL_TIM_PWM_Start(&htim4, TIM_CHANNEL_4) != HAL_OK) Error_Handler();
    HAL_Delay(300);
    ps2_configure();
    last_config = HAL_GetTick(); last_poll = last_config;
}


void Robot_Task(void)
{
    
    uint32_t now = HAL_GetTick();
    if ((uint32_t)(now - last_poll) < 20) return;
    if ((uint32_t)(now - last_poll) > 100) Robot_Stop();
    last_poll = now;
    
    Pad p;
    if (!ps2_read(&p)) {
        g_robot_status.connected = 0;
        ++g_robot_status.bad_frames;
        Robot_Stop(); previous_buttons = 0;
        if ((uint32_t)(now - last_config) >= 1000) {
            ps2_configure(); last_config = HAL_GetTick(); last_poll = last_config;
        }
        return;
    }
    g_robot_status.connected = 1;
    g_robot_status.buttons = p.buttons;
    g_robot_status.lx = p.lx; g_robot_status.ly = p.ly;
    g_robot_status.rx = p.rx; g_robot_status.ry = p.ry;
    if (healthy_frames < 10) ++healthy_frames;
    
    uint16_t pressed = p.buttons & (uint16_t)~previous_buttons;
    previous_buttons = p.buttons;
    
    
    int16_t x = 1000 * (!!(p.buttons & LEFT) - !!(p.buttons & RIGHT));
    int16_t y = 1000 * (!!(p.buttons & DOWN) - !!(p.buttons & UP));
    
    uint8_t dpad_active = (p.buttons & (UP | DOWN | LEFT | RIGHT)) != 0;
    int16_t z = dpad_active ? 0 : axis(p.rx);
    
    if (p.buttons & SELECT) { Robot_Stop(); return; }
    if (!armed) {
        if (healthy_frames >= 10 && (pressed & START) && !x && !y && !z &&
            !(p.buttons & (uint16_t)~START) && !axis(p.ry) && !axis(p.lx) && !axis(p.ly)) {
            armed = 1; g_robot_status.armed = 1;
            HAL_GPIO_WritePin(GPIOB, GPIO_PIN_12, GPIO_PIN_SET);
            HAL_Delay(2); 
        }
        return;
    }
    
    uint8_t block_drive = Arm_Update(p.buttons, pressed, p.ry, now);
    if (block_drive) drive_rearm_needed = 1;
    if (!(p.buttons & R1)) drive_rearm_needed = 0;
    
    if (!(p.buttons & R1) || block_drive || drive_rearm_needed) {
        for (uint8_t i = 0; i < 4; ++i) {
            applied[i] = 0; reversal_wait[i] = 0; motor_write(i, 0);
        }
    } else {
        
        drive(x, y, z, (p.buttons & L1) ? ROBOT_FAST_LIMIT : ROBOT_DRIVE_LIMIT);
    }
}
