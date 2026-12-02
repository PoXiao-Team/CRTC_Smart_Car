/**
 * Robot compatibility interface; MeArm status and API are in arm.h.
 */
#ifndef CRTC_ROBOT_H
#define CRTC_ROBOT_H
#include "main.h"


void Robot_Init(void); 
void Robot_Task(void); 
void Robot_Stop(void); 


#define ROBOT_DRIVE_LIMIT 500  
#define ROBOT_FAST_LIMIT 750  
#define ROBOT_DEADZONE 18     



#define SHOVEL_MIN_US 600   
#define SHOVEL_INITIAL_US 1500 
#define SHOVEL_MAX_US 2000  
#define SHOVEL_STEP_US 10      
#define SHOVEL_SETTLE_MS 500
#define SHOVEL_DUMP_HOLD_MS 800

enum { SHOVEL_IDLE, SHOVEL_TO_DOWN, SHOVEL_WAIT_DOWN,
       SHOVEL_TO_DUMP, SHOVEL_WAIT_DUMP, SHOVEL_RETURN, SHOVEL_WAIT_RETURN };

typedef struct {
    uint16_t servo_us, down_us, dump_us, buttons; 
    uint8_t connected, armed, ps2_mode, shovel_state, taught_mask; 
    uint8_t lx, ly, rx, ry; 
    uint32_t bad_frames; 
} RobotStatus;
extern volatile RobotStatus g_robot_status;
#endif
