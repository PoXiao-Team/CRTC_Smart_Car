#include "car_control.h"

static uint16_t ServoStep(uint16_t value, uint8_t increase, uint8_t decrease,
                          uint16_t minimum, uint16_t maximum, uint16_t step)
{
    uint32_t next;

    /* Clamp before arithmetic as well as after it; never wrap through zero. */
    if (value < minimum) value = minimum;
    if (value > maximum) value = maximum;
    if (increase && !decrease) {
        next = (uint32_t)value + step;
        value = (next > maximum) ? maximum : (uint16_t)next;
    } else if (decrease && !increase) {
        value = ((uint32_t)value < (uint32_t)minimum + step)
              ? minimum : (uint16_t)(value - step);
    }
    return value;
}

void CarControl_Init(CarControl *state)
{
    state->mg995_us = MG995_START_US;
    state->sg90_us = SG90_START_US;
    state->motor_pwm_us = 0u;
    state->motion = CAR_STOP;
    state->ready = 0u;
    state->neutral_frames = 0u;
}

void CarControl_Update(CarControl *state, uint8_t valid,
                       uint8_t btn1, uint8_t btn2)
{
    uint8_t direction = (uint8_t)(btn1 & 0xf0u);
    uint8_t rotation = (uint8_t)(btn2 & 0x0cu);

    state->motion = CAR_STOP;
    state->motor_pwm_us = 0u;
    if (!valid) {
        state->ready = 0u;
        state->neutral_frames = 0u;
        return; /* Keep the last servo positions; do not home on link loss. */
    }

    if (!state->ready) {
        /* Unassigned SELECT/START/L3/R3 never affect the controller. */
        if (direction == 0u && btn2 == 0u) {
            ++state->neutral_frames;
            if (state->neutral_frames >= CAR_NEUTRAL_FRAMES) {
                state->ready = 1u;
            }
        } else {
            state->neutral_frames = 0u;
        }
        return;
    }

    /* Preserve the original rotation priority. Opposing rotations stop. */
    if (rotation == 0x08u) {
        state->motion = CAR_CLOCKWISE;
    } else if (rotation == 0x04u) {
        state->motion = CAR_COUNTERCLOCKWISE;
    } else if (rotation == 0u) {
        /* New front = original rear: rotate translation coordinates by 180 deg.
         * CAR_* and the GPIO driver retain their original chassis references.
         * Yaw sense is unchanged by a 180-degree change of heading. */
        switch (direction) {
        case 0x10u: state->motion = CAR_DOWN; break;
        case 0x40u: state->motion = CAR_UP; break;
        case 0x80u: state->motion = CAR_RIGHT; break;
        case 0x20u: state->motion = CAR_LEFT; break;
        case 0x90u: state->motion = CAR_RIGHT_DOWN; break;
        case 0x30u: state->motion = CAR_LEFT_DOWN; break;
        case 0xc0u: state->motion = CAR_RIGHT_UP; break;
        case 0x60u: state->motion = CAR_LEFT_UP; break;
        default: break; /* Released or impossible direction combination. */
        }
    }

    if (state->motion != CAR_STOP) {
        switch (btn2 & 0x03u) {
        case 0x01u: state->motor_pwm_us = 5000u; break;
        case 0x02u: state->motor_pwm_us = 15000u; break;
        case 0x03u: state->motor_pwm_us = CAR_PWM_PERIOD_US; break;
        default: state->motor_pwm_us = 10000u; break;
        }
    }

    /* Triangle=up, circle=down. Reverse the installed axis in the config. */
    state->mg995_us = ServoStep(state->mg995_us,
#if MG995_REVERSED
                               (uint8_t)(btn2 & 0x20u),
                               (uint8_t)(btn2 & 0x10u),
#else
                               (uint8_t)(btn2 & 0x10u),
                               (uint8_t)(btn2 & 0x20u),
#endif
                               MG995_MIN_US, MG995_MAX_US, MG995_STEP_US);
    state->sg90_us = ServoStep(state->sg90_us,
                              (uint8_t)(btn2 & 0x80u),
                              (uint8_t)(btn2 & 0x40u),
                              SG90_MIN_US, SG90_MAX_US, SG90_STEP_US);
}
