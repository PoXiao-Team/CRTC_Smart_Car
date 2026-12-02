#include "arm.h"
#include "tim.h"

enum { ARM_L2=1u<<8, ARM_R2=1u<<9, ARM_L1=1u<<10,
       ARM_TRIANGLE=1u<<12, ARM_CIRCLE=1u<<13,
       ARM_CROSS=1u<<14, ARM_SQUARE=1u<<15 };
static const uint16_t minimum[4] = {1000,1000,1000,1000};
static const uint16_t maximum[4] = {2000,2000,2000,2000};
static const uint16_t initial[4] = {1500,1500,1500,1500};
static uint16_t points[ARM_POINTS][4];
static uint32_t settled_since;
static uint8_t settling;
volatile ArmStatus g_arm = {.pulse={1500,1500,1500,1500}};

static void output(void)
{
    __HAL_TIM_SET_COMPARE(&htim4,TIM_CHANNEL_2,(g_arm.enabled & 1u) ? g_arm.pulse[0] : 0);
    __HAL_TIM_SET_COMPARE(&htim4,TIM_CHANNEL_3,(g_arm.enabled & 2u) ? g_arm.pulse[1] : 0);
    __HAL_TIM_SET_COMPARE(&htim4,TIM_CHANNEL_4,(g_arm.enabled & 4u) ? g_arm.pulse[2] : 0);
    __HAL_TIM_SET_COMPARE(&htim2,TIM_CHANNEL_1,(g_arm.enabled & 8u) ? g_arm.pulse[3] : 0);
}

void Arm_Stop(void)
{
    g_arm.enabled=0;
    g_arm.count=0;
    g_arm.playing=0;
    g_arm.point=0;
    settling=0;
    output();
}

uint8_t Arm_Update(uint16_t buttons, uint16_t pressed, uint8_t stick_y, uint32_t now)
{
    uint8_t block = g_arm.playing || (buttons & (ARM_L2|ARM_R2|ARM_L1|ARM_TRIANGLE|ARM_CROSS));
    if (pressed & ARM_CROSS && !(buttons & ARM_L2)) {
        g_arm.playing=0;
        settling=0;
    } else if (buttons & ARM_L2) {
        g_arm.playing=0;
        settling=0;
        const uint16_t select_keys[4]={ARM_SQUARE,ARM_CIRCLE,ARM_TRIANGLE,ARM_CROSS};
        for (uint8_t joint=0;joint<4;++joint) {
            if (pressed & select_keys[joint]) {
                g_arm.selected=joint;
                if (!(g_arm.enabled & (1u<<joint))) g_arm.pulse[joint]=initial[joint];
                g_arm.enabled |= (uint8_t)(1u<<joint);
            }
        }
        uint8_t joint=g_arm.selected;
        if (g_arm.enabled & (1u<<joint)) {
            int32_t pulse=g_arm.pulse[joint];
            if (stick_y<110) pulse+=4;
            if (stick_y>146) pulse-=4;
            if (pulse<minimum[joint]) pulse=minimum[joint];
            if (pulse>maximum[joint]) pulse=maximum[joint];
            g_arm.pulse[joint]=(uint16_t)pulse;
        }
    } else if (!g_arm.playing) {
        if ((buttons & ARM_L1) && (pressed & ARM_SQUARE) &&
            g_arm.enabled==15 && g_arm.count<ARM_POINTS) {
            for (uint8_t joint=0;joint<4;++joint) points[g_arm.count][joint]=g_arm.pulse[joint];
            ++g_arm.count;
        }
        if ((buttons & ARM_L1) && (pressed & ARM_CIRCLE)) g_arm.count=0;
        if ((pressed & ARM_TRIANGLE) && g_arm.enabled==15 && g_arm.count>=2) {
            g_arm.playing=1;
            g_arm.point=0;
            settling=0;
        }
    } else {
        uint8_t arrived=1;
        for (uint8_t joint=0;joint<4;++joint) {
            int32_t pulse=g_arm.pulse[joint];
            int32_t target=points[g_arm.point][joint];
            if (pulse<target) pulse += target-pulse>4 ? 4 : target-pulse;
            if (pulse>target) pulse -= pulse-target>4 ? 4 : pulse-target;
            g_arm.pulse[joint]=(uint16_t)pulse;
            if (pulse!=target) arrived=0;
        }
        if (arrived) {
            if (!settling) { settled_since=now; settling=1; }
            if ((uint32_t)(now-settled_since)>=600) {
                settling=0;
                if (++g_arm.point>=g_arm.count) { g_arm.playing=0; g_arm.point=0; }
            }
        }
    }
    output();
    return block;
}
