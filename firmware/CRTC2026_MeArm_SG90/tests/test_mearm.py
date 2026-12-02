import os, struct, json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0

root = Path(__file__).resolve().parents[1]
binary = root / 'build/CRTC2026_MeArm_SG90.elf'
with binary.open('rb') as f:
    elf = ELFFile(f)
    segments = [(s['p_vaddr'], s.data()) for s in elf.iter_segments() if s['p_type'] == 'PT_LOAD']
    symbols = {s.name: s['st_value'] for s in elf.get_section_by_name('.symtab').iter_symbols()}

u = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
u.mem_map(0x08000000, 0x10000)
u.mem_map(0x20000000, 0x5000)
u.mem_map(0x40000000, 0x30000)
u.mem_map(0xE000E000, 0x2000)
for address, data in segments:
    u.mem_write(address, data)

def write32(address, value): u.mem_write(address, struct.pack('<I', value))
def inputs():
    return (list(struct.unpack('<4I',u.mem_read(0x40000434,16))),
            list(struct.unpack('<4I',u.mem_read(0x40012C34,16))))
def ccr():
    f,r=inputs();return [a+b for a,b in zip(f,r)]
def signed_pwm():
    f,r=inputs();return [a-b for a,b in zip(f,r)]
def state(name): return u.mem_read(symbols[name], 1)[0]
def call(name, arg=0):
    u.reg_write(UC_ARM_REG_SP, 0x20004F00)
    u.reg_write(UC_ARM_REG_LR, 0x0800FF01)
    u.reg_write(UC_ARM_REG_R0, arg)
    u.emu_start(symbols[name] | 1, 0x0800FF00, count=200000)
    assert u.reg_read(UC_ARM_REG_PC) == 0x0800FF00, 'Execution did not return'
    return u.reg_read(UC_ARM_REG_R0)

tick = 0
responses = []
def hook(uc, address, size, data):
    if address == (symbols['HAL_GetTick'] & ~1):
        uc.reg_write(UC_ARM_REG_R0, tick)
    elif address == (symbols['ps2_byte'] & ~1):
        assert responses, 'Unexpected PS2 transfer'
        uc.reg_write(UC_ARM_REG_R0, responses.pop(0))
    elif address in [(symbols['delay_us'] & ~1), (symbols['HAL_Delay'] & ~1), (symbols['ps2_configure'] & ~1)]:
        pass
    else:
        return
    uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR))
main_hook_id = u.hook_add(UC_HOOK_CODE, hook)
write32(symbols['htim3'], 0x40000400)
write32(symbols['htim1'], 0x40012C00)
write32(symbols['htim4'], 0x40000800)
write32(0x4000042C, 999)
write32(0x40012C2C, 999)
write32(0x4000082C, 19999)

checks = []
def check(name, condition):
    assert condition, name
    checks.append(name)
def frame(buttons=0, lx=128, ly=128, rx=128, mode=0x73, marker=0x5A):
    global tick, responses
    tick = (tick + 20) & 0xFFFFFFFF
    raw = (~buttons) & 0xFFFF
    responses = [0xFF, mode, marker, raw & 255, raw >> 8]
    if mode in (0x73, 0x79, 0x53): responses += [rx, 128, lx, ly]
    if mode == 0x79: responses += [0] * 12
    call('Robot_Task')
    assert not responses, 'Frame length mismatch'
    forward,reverse=inputs()
    assert all(not(a and b) for a,b in zip(forward,reverse)), 'Both bridge inputs PWM simultaneously'
    assert all(0<=v<=750 for v in forward+reverse),'Motor pulse exceeds configured bounds'

write32(symbols['htim2'],0x40000000)
write32(0x4000002C,19999)
START=1<<3; SELECT=1; R1=1<<11; UP=1<<4
L2=1<<8; L1=1<<10; TRIANGLE=1<<12; CIRCLE=1<<13; CROSS=1<<14; SQUARE=1<<15
def armbyte(offset): return u.mem_read(symbols['g_arm']+offset,1)[0]
def pulses(): return list(struct.unpack('<4H',u.mem_read(symbols['g_arm'],8)))
def servo_outputs():
    return list(struct.unpack('<3I',u.mem_read(0x40000838,12)))+[struct.unpack('<I',u.mem_read(0x40000034,4))[0]]
call('Robot_Stop')
check('Boot stop zeros all four servo outputs',servo_outputs()==[0]*4)
for _ in range(12): frame()
frame(START);frame()
check('START alone leaves servos disabled',state('armed')==1 and servo_outputs()==[0]*4)
for joint,key in enumerate([SQUARE,CIRCLE,TRIANGLE,CROSS]):
    frame(L2|key);frame()
    check('Select enables joint '+str(joint),armbyte(8)==(1<<(joint+1))-1)
check('All four PWM channels routed',servo_outputs()==[1500]*4)
for _ in range(200): frame(L2,rx=0)
check('Unused X axis does not move selected joint',pulses()==[1500]*4)
# Feed right Y directly using the retained packet hook.
def jog(raw_y):
    global tick,responses
    tick=(tick+20)&0xFFFFFFFF
    raw=(~L2)&0xFFFF
    responses=[0xFF,0x73,0x5A,raw&255,raw>>8,128,raw_y,128,128]
    call('Robot_Task')
for _ in range(200): jog(0)
check('Jog upper clamp',pulses()[3]==2000 and pulses()[:3]==[1500]*3)
for _ in range(300): jog(255)
check('Jog lower clamp',pulses()[3]==1000)
frame(L1|SQUARE);frame()
for _ in range(20): jog(0)
frame(L1|SQUARE);frame()
check('Two waypoints stored',armbyte(10)==2)
frame(TRIANGLE)
check('Replay starts',armbyte(11)==1)
for _ in range(250): frame(R1|UP)
check('Replay completes',armbyte(11)==0 and pulses()[3]==1080)
check('Held R1 cannot drive after replay',ccr()==[0]*4)
frame()
for _ in range(20): frame(R1|UP)
check('Drive restores after R1 released',ccr()==[500]*4)
frame(TRIANGLE);frame(CROSS)
check('Cancel holds servos',armbyte(11)==0 and all(servo_outputs()))
for _ in range(30): frame(L1|SQUARE);frame()
check('Waypoint capacity bounded',armbyte(10)==24)
frame(marker=0)
check('Invalid packet stops all motors and servos',ccr()==[0]*4 and servo_outputs()==[0]*4 and armbyte(10)==0)
for _ in range(12):frame()
frame(START);frame();frame(L2|SQUARE)
frame(SELECT)
check('SELECT disables outputs and clears teaching',servo_outputs()==[0]*4 and armbyte(8)==0 and armbyte(10)==0)
print(json.dumps({'result':'PASS','count':len(checks),'checks':checks,'limitations':'ARM ELF simulation; no hardware timing, mechanics, power or radio validation'},ensure_ascii=False,indent=2))

