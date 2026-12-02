#ifndef CRTC_MEARM_H
#define CRTC_MEARM_H
#include <stdint.h>
#define ARM_POINTS 24
typedef struct {
    uint16_t pulse[4];
    uint8_t enabled, selected, count, playing, point;
} ArmStatus;
extern volatile ArmStatus g_arm;
void Arm_Stop(void);
uint8_t Arm_Update(uint16_t buttons, uint16_t pressed, uint8_t stick_y, uint32_t now);
#endif
