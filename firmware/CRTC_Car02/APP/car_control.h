#ifndef CAR_CONTROL_H
#define CAR_CONTROL_H

#include <stdint.h>

/* Calibrate these values with the actual mechanism before extending travel. */
#define CAR_CONTROL_PERIOD_MS       20u
#define CAR_NEUTRAL_FRAMES          3u
#define CAR_PWM_PERIOD_US           20000u
/* Nominal 180-degree command span; actual end stops require calibration. */
#define MG995_MIN_US                500u
#define MG995_MAX_US                2500u
#define MG995_START_US              1500u
#define MG995_STEP_US               10u
/* Set to 1 if triangle moves the installed mechanism down instead of up. */
#define MG995_REVERSED              0u
#define SG90_MIN_US                 500u
#define SG90_MAX_US                 2500u
#define SG90_START_US               1500u
#define SG90_STEP_US                10u

#if MG995_MIN_US == 0 || MG995_MIN_US > MG995_START_US || MG995_START_US > MG995_MAX_US || MG995_MAX_US >= CAR_PWM_PERIOD_US || MG995_STEP_US == 0
#error Invalid MG995 pulse settings
#endif
#if MG995_REVERSED != 0 && MG995_REVERSED != 1
#error MG995_REVERSED must be 0 or 1
#endif
#if SG90_MIN_US > SG90_START_US || SG90_START_US > SG90_MAX_US || SG90_MAX_US >= CAR_PWM_PERIOD_US || SG90_STEP_US == 0
#error Invalid SG90 pulse settings
#endif
#if CAR_NEUTRAL_FRAMES == 0 || CAR_NEUTRAL_FRAMES > 255
#error Invalid neutral frame count
#endif

typedef enum {
    CAR_STOP = 0,
    CAR_UP,
    CAR_DOWN,
    CAR_LEFT,
    CAR_RIGHT,
    CAR_LEFT_UP,
    CAR_RIGHT_UP,
    CAR_LEFT_DOWN,
    CAR_RIGHT_DOWN,
    CAR_CLOCKWISE,
    CAR_COUNTERCLOCKWISE
} CarMotion;

typedef struct {
    uint16_t mg995_us;
    uint16_t sg90_us;
    uint16_t motor_pwm_us;
    CarMotion motion;
    uint8_t ready;
    uint8_t neutral_frames;
} CarControl;

void CarControl_Init(CarControl *state);
/* One call per control period. Buttons use the decoded pressed=1 format. */
void CarControl_Update(CarControl *state, uint8_t valid,
                       uint8_t btn1, uint8_t btn2);

#endif
