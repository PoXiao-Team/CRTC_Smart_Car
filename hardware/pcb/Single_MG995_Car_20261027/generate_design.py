"""Single-MG995 carrier planning package. No footprints, routing or Gerber.

Draw PNG and editable SVG with the same primitives. Pin numbers on new carrier
connectors are defined here, never inferred from module pad positions.
"""
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont
import base64, csv, html, json, math, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
INK='#203444'; GRAY='#607181'; RED='#bd493e'; BLUE='#246ba0'
GREEN='#287966'; ORANGE='#b46b1b'; GND='#535d65'; LIGHT='#f3f6f9'
FP='C:/Windows/Fonts/msyh.ttc'; FB='C:/Windows/Fonts/msyhbd.ttc'

class Sheet:
    def __init__(self,w,h,title,subtitle):
        self.w,self.h=w,h
        self.im=Image.new('RGB',(w,h),'white'); self.d=ImageDraw.Draw(self.im)
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">', '<rect width="100%" height="100%" fill="white"/>']
        self.text(45,25,title,36,INK,True); self.text(45,83,subtitle,23,GRAY)
    def text(self,x,y,t,size=23,color=INK,bold=False):
        self.d.text((x,y),t,font=ImageFont.truetype(FB if bold else FP,size),fill=color)
        self.svg.append(f'<text x="{x}" y="{y+size}" font-family="Microsoft YaHei,sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{html.escape(t)}</text>')
    def rect(self,x,y,w,h,color=INK,fill=None,dash=False,width=2):
        if fill: self.d.rectangle((x,y,x+w,y+h),fill=fill)
        if not dash:self.d.rectangle((x,y,x+w,y+h),outline=color,width=width)
        else:
            for a,b in [((x,y),(x+w,y)),((x+w,y),(x+w,y+h)),((x+w,y+h),(x,y+h)),((x,y+h),(x,y))]:self.line([a,b],color,width,True,svg=False)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}" stroke="{color}" stroke-width="{width}"'+(' stroke-dasharray="10 7"' if dash else '')+'/>')
    def line(self,pts,color=BLUE,width=3,dash=False,svg=True):
        if dash:
            for (x,y),(xx,yy) in zip(pts,pts[1:]):
                length=math.hypot(xx-x,yy-y)
                if not length:continue
                for start in range(0,int(length),18):
                    end=min(start+10,length)
                    self.d.line((x+(xx-x)*start/length,y+(yy-y)*start/length,x+(xx-x)*end/length,y+(yy-y)*end/length),fill=color,width=width)
        else:self.d.line(pts,fill=color,width=width)
        if svg:self.svg.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+f'" fill="none" stroke="{color}" stroke-width="{width}"'+(' stroke-dasharray="10 8"' if dash else '')+'/>')
    def circle(self,x,y,r,color=INK,fill=None,width=2):
        self.d.ellipse((x-r,y-r,x+r,y+r),outline=color,fill=fill,width=width)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" stroke="{color}" stroke-width="{width}" fill="{fill or "none"}"/>')
    def pin(self,x,y,name,left=True,color=INK,size=23):
        self.circle(x,y,4,color,color)
        tw=self.d.textlength(name,font=ImageFont.truetype(FP,size))
        self.text(x+14 if left else x-tw-14,y-17,name,size,color)
    def block(self,x,y,w,h,title,lines=(),color=INK,fill='white',size=23,dash=False):
        self.rect(x,y,w,h,color,fill,dash)
        self.text(x+16,y+13,title,26,color,True)
        for i,t in enumerate(lines):self.text(x+16,y+57+i*35,t,size,INK)
    def footer(self,t):
        self.text(45,self.h-85,t,22,GRAY)
        self.text(45,self.h-45,'2026-10-27 · 单MG995小车 · 布局/接线设计草案；未完成封装、ERC/DRC与实物验证。',21,GRAY)
    def save(self,name):
        self.im.save(ROOT/(name+'.png'))
        (ROOT/(name+'.svg')).write_text('\n'.join(self.svg+['</svg>']),encoding='utf-8')

# Logical electrical source of truth; wheel map follows the current robot.c.
pins=[]; groups=defaultdict(list)
def pin(ref,terminal,net,note=''):
    pins.append(dict(ref=ref,pin=terminal,net=net,note=note))
def pair(ref,net,note=''):
    pin(ref,'1',net,note);pin(ref,'2','GND')
pair('JBAT','VBAT_SW','外部保护/保险/总开关之后的2S电池正极；不是稳压5V')
for ref,rail in [('JPWR_L','+5V_LOGIC'),('JPWR_S','VSERVO')]:
    for n,net,note in [('1','VBAT_SW','到mini IN+'),('2','GND','到mini IN−'),('3',rail,'由mini OUT+返回'),('4','GND','由mini OUT−返回')]:pin(ref,n,net,note)
pin('UMCU','5V','+5V_LOGIC','最小系统板输入，不是裸芯片VDD')
pin('UMCU','3V3','+3V3','核心板板载稳压输出，只供支持3.3V的PS2')
pin('UMCU','GND(all)','GND','所有实际GND脚接地；不经核心板走动力回流')
motors=[('UDRV1','A','LF','左前','PB0','PA10'),('UDRV1','B','LR','左后','PA6','PA8'),('UDRV2','A','RF','右前','PB1','PA11'),('UDRV2','B','RR','右后','PA7','PA9')]
# 80x80 placement revision: each driver serves one side; GPIO-to-wheel map stays fixed.
zones=[
    ('JBAT',30,73,20,6,'板后侧入口；端子未选型'),
    ('JPS2',31,2,18,6,'前侧6针接口；非接收器本体轮廓'),
    ('JSG1',31,10,18,6,'前侧G/V/S接口；MG995安装位置仍未知'),
    ('BUCK_L',8,5,20,12,'mini①，短线接JPWR_L，实物尺寸待量'),
    ('BUCK_S',52,5,20,12,'mini②，短线接JPWR_S，实物尺寸待量'),
    ('UMCU',28,18,24,52,'纵向放置，USB/SWD插线方向待实物核对'),
    ('UDRV1',9,32,17,24,'左侧驱动：A左前，B左后；输出侧朝左'),
    ('UDRV2',54,32,17,24,'右侧驱动：A右前，B右后；输出侧朝右'),
    ('JM_LF',1,23,6,10,'左边缘偏前，接左前电机，两线向左出板'),
    ('JM_LR',1,59,6,10,'左边缘偏后，接左后电机，两线向左出板'),
    ('JM_RF',73,23,6,10,'右边缘偏前，接右前电机，两线向右出板'),
    ('JM_RR',73,59,6,10,'右边缘偏后，接右后电机，两线向右出板'),
]
for ref,ch,wheel,cn,p1,p2 in motors:
    for n,mcu in [(1,p1),(2,p2)]:
        net=f'M_{wheel}_IN{n}';pin('UMCU',mcu,net);pin(ref,f'{ch}IN{n}',net)
    for n in (1,2):
        net=f'M_{wheel}_OUT{n}';pin(ref,f'{ch}O{n}',net);pin(f'JM_{wheel}',str(n),net,f'{cn}电机线{n}；新车需逐轮确认方向')
for ref in ['UDRV1','UDRV2']:
    pin(ref,'VM','VBAT_SW','本版电机直供2S；红板电压/电流/热能力待确认')
    pin(ref,'GND(all)','GND','全部GND接动力回流')
    pin(ref,'STBY/nSLEEP','DRV_EN','确认实物脚及其上拉/下拉电路')
pin('UMCU','PB12','DRV_EN'); pair('REN','DRV_EN','10kΩ；使能下拉，确认模块无强上拉冲突')
for n,net in [('1','GND'),('2','+3V3'),('3','PS2_ATT'),('4','PS2_CLK'),('5','PS2_CMD'),('6','PS2_DAT')]:pin('JPS2',n,net,'新载板自定义针序；接收器端按丝印接')
for mcu,net in [('PB3','PS2_ATT'),('PB4','PS2_CLK'),('PB5','PS2_CMD'),('PB6','PS2_DAT')]:pin('UMCU',mcu,net)
pin('UMCU','PB7','SRV_PWM_MCU','TIM4 CH2；先按50Hz规划，行程重新标定')
pin('RS1','1','SRV_PWM_MCU','220Ω初值');pin('RS1','2','SRV_PWM','220Ω初值')
pair('RPD1','SRV_PWM','10kΩ；信号下拉，不能代替舵机断电')
for n,net in [('1','GND'),('2','VSERVO'),('3','SRV_PWM')]:pin('JSG1',n,net,'G/V/S自定义针序；匹配插头方向及电流能力')
caps=[('CIN','VBAT_SW','220–470μF/16V'),('CM1','VBAT_SW','220–470μF/16V，紧贴UDRV1'),('CM2','VBAT_SW','220–470μF/16V，紧贴UDRV2'),('CL','+5V_LOGIC','47–100μF/10V'),('CS','VSERVO','470–1000μF/10V，靠JSG1')]
for ref,rail,value in caps:
    pair(ref,rail,value+'；1=电解正极、2=负极；初值，依模块稳定性和浪涌核对')
    pair(ref+'_HF',rail,'100nF；电池网≥25V，5V网≥10V')
pair('CPS2','+3V3','100nF，靠JPS2')
for rail in ['VBAT_SW','+5V_LOGIC','VSERVO','+3V3','GND']:pin('TP_'+rail.replace('+',''),'1',rail,'测试点，不能作为动力接线口')

def csvfile(name,rows):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
csvfile('pin_connections.csv',pins)
for p in pins:groups[p['net']].append(p['ref']+'.'+p['pin'])
csvfile('net_summary.csv',[dict(net=k,endpoints='；'.join(v)) for k,v in groups.items()])

# 1 — place the carrier in the car's front/rear and left/right coordinate system.
s=Sheet(2040,1510,'① 80×80mm PCB布局｜左右各一块DRV，四轮就近出线','上方为车头、下方为车尾；端子朝对应车轮出线。功能占位图，模块尺寸和底盘孔距仍待实测。')
bx,by,scale=140,210,12.5
def xy(x,y):return bx+x*scale,by+y*scale
s.rect(bx,by,1000,1000,GREEN,'#eef6f2',width=4)
for xx in [4,76]:
    for yy in [4,76]:
        x,y=xy(xx,yy);s.circle(x,y,37.5,'#b9c9c0');s.circle(x,y,20,GREEN,'white')
s.line([(bx,177),(bx+1000,177)],GRAY,2);s.text(bx+170,136,'80mm',24,GRAY)
s.line([(96,by),(96,by+1000)],GRAY,2);s.text(17,680,'80mm',22,GRAY)
s.text(bx+410,137,'车头 ↑',27,INK,True)
s.text(140,1230,'车尾 ↓  /  4×M3孔Ø3.2，孔中心暂定(4,4)、(76,4)、(4,76)、(76,76)mm。',23,GRAY)
s.text(140,1271,'80×80mm是本版目标；模块含插座、插头及工具空间是否放得下，尚未确认。',24,RED)
def route(points,c,w=5):s.line([xy(*p) for p in points],c,w,True)
# Power is distributed along the rear/perimeter, not through the core board.
route([(40,73),(40,71),(27,71),(27,20),(18,20),(18,17)],RED,5)
route([(40,71),(53,71),(53,20),(62,20),(62,17)],RED,5)
route([(27,57),(23,57),(23,56)],RED,5)
route([(53,57),(57,57),(57,56)],RED,5)
route([(28,11),(29,11),(29,18),(31,18)],BLUE,4)
route([(52,11),(49,11),(49,13)],ORANGE,5)
route([(40,18),(40,16)],BLUE,4)
route([(28,40),(26,40)],BLUE,4)
route([(52,40),(54,40)],BLUE,4)
# Two physical H-bridge outputs per motor stay on the same side of the PCB.
for side in ['L','R']:
    dx,px,mid=(9,7,8) if side=='L' else (71,73,72)
    for off in [0,0.6]:
        route([(dx,37+off),(mid-off if side=='L' else mid+off,37+off),(mid-off if side=='L' else mid+off,28+off),(px,28+off)],GREEN,3)
        route([(dx,50+off),(mid-off if side=='L' else mid+off,50+off),(mid-off if side=='L' else mid+off,64+off),(px,64+off)],GREEN,3)
for ref,x,y,w,h,note in zones:
    xx,yy=xy(x,y);ww,hh=w*scale,h*scale
    if ref in ['BUCK_L','BUCK_S']:
        islogic=ref=='BUCK_L';c=BLUE if islogic else ORANGE
        s.rect(xx,yy,ww,hh,c,'white');s.text(xx+12,yy+9,'mini① 逻辑5V' if islogic else 'mini② 舵机5V',25,c,True)
        s.text(xx+12,yy+51,'JPWR_L' if islogic else 'JPWR_S',22,c)
        s.text(xx+12,yy+91,'短线转接，尺寸待量',20,GRAY)
    elif ref=='UMCU':
        s.block(xx,yy,ww,hh,'STM32F103C8T6',['最小系统板','','GPIO→轮位保持原映射','','左侧：PB0/PA10 → LF','            PA6/PA8 → LR','','右侧：PB1/PA11 → RF','            PA7/PA9 → RR','','PB12 → 两DRV使能','PB7 → MG995信号','','USB/SWD插线空间待核对'],BLUE,size=20)
    elif ref in ['UDRV1','UDRV2']:
        left=ref=='UDRV1'
        s.block(xx,yy,ww,hh,'DRV① 左侧' if left else 'DRV② 右侧',[
            'A → 左前LF' if left else 'A → 右前RF','B → 左后LR' if left else 'B → 右后RR','','输出侧朝左 ←' if left else '输出侧朝右 →','VM=VBAT_SW'],GREEN,size=21)
    elif ref.startswith('JM_'):
        name=ref[3:];s.rect(xx,yy,ww,hh,GREEN,'white')
        s.text(xx+9,yy+12,name,23,GREEN,True);s.text(xx+9,yy+55,dict(LF='左前',LR='左后',RF='右前',RR='右后')[name],18,GREEN)
    else:
        c=RED if ref=='JBAT' else ORANGE if ref=='JSG1' else BLUE
        s.rect(xx,yy,ww,hh,c,'white')
        s.text(xx+12,yy+14,{'JBAT':'JBAT  + / −','JPS2':'JPS2  6针','JSG1':'JSG1  G/V/S'}[ref],22,c,True)
s.text(*xy(10,23),'CM1就近去耦',19,GREEN)
s.text(*xy(55,23),'CM2就近去耦',19,GREEN)
s.text(*xy(9,62),'信号电阻/电容预留',18,GRAY)
s.text(*xy(9,68),'VBAT_SW分配',18,RED)
sx=1210
s.text(sx,210,'四轮电机线这样接',31,INK,True)
for i,(title,desc) in enumerate([
    ('左前 LF','DRV① A → 左边缘前端子 → 左前TT'),
    ('左后 LR','DRV① B → 左边缘后端子 → 左后TT'),
    ('右前 RF','DRV② A → 右边缘前端子 → 右前TT'),
    ('右后 RR','DRV② B → 右边缘后端子 → 右后TT')]):
    yy=280+i*105;s.text(sx,yy,title,26,GREEN,True);s.text(sx,yy+42,desc,23,INK)
s.block(sx,735,740,185,'这里有两段线路',['板内：DRV输出 → 同侧2P电机端子（两条铜线）','板外：2P端子 → 对应TT电机（两根电机线）','外部电机线不需要从另一侧绕过STM32。'],GREEN,size=23)
s.block(sx,955,740,190,'80×80mm的布置边界',['两mini放前部，中间放核心板，两DRV分列左右。','模块框暂为占位；安装方向需按实物输出针核对。','实际封装、电流线宽、散热与插头空间仍待核算。'],GRAY,fill=LIGHT,size=23)
s.text(sx,1190,'虚线只表达板内网络走向，未完成物理布线。',23,GRAY)
s.text(140,1330,'左右分驱动会改变红板A/B接法；接线表已同步，MCU引脚到车轮的对应关系保持不变。',25,INK)
s.footer('供电仍按图②；新的红板通道分配按图③与接线表。实际底盘孔位、端子方向仍需实物确认。')
s.save('01_pcb_layout')

# 2 — three power branches, two existing buck modules.
s=Sheet(1880,1270,'② 电源树｜两块mini分别供逻辑和MG995','依据用户提供的TT标识DC 3–9V；电机支路暂按2S直供，仍须确认红板、电池和电机电流。')
s.block(465,145,950,150,'2S 18650 → 保护 / 保险 / 总开关 → JBAT',['普通4.2V满充锂离子：标称7.4V，满电8.4V；电芯种类、保护板需核对','若用于要求遥控切电的比赛，官方继电器在此受控路径中按实物接线'],RED,size=23)
s.line([(940,295),(940,350),(315,350),(315,405)],RED,5)
s.line([(940,350),(1565,350),(1565,405)],RED,5)
s.line([(940,350),(940,405)],RED,5)
for x in [315,940,1565]:s.circle(x,350,5,RED,RED)
s.text(990,307,'VBAT_SW：受控电池正极',24,RED,True)
s.block(65,405,500,215,'两块DRV8833红板',['VM ← VBAT_SW（不是5V稳压）','全部GND ← 公共地','不经过mini；每块带两个电机','红板电容耐压、针脚及热能力待确认'],RED,size=23)
s.block(690,405,500,215,'mini①：逻辑电源',['IN+ ← VBAT_SW；IN− ← GND','OUT+ → +5V_LOGIC（标称5V）','OUT− → GND','只供最小系统板与接收器'],BLUE,size=23)
s.block(1315,405,500,215,'mini②：MG995专用',['IN+ ← VBAT_SW；IN− ← GND','OUT+ → VSERVO（标称5V）','OUT− → GND','5V标识不代表电流一定够用'],ORANGE,size=23)
for x,c in [(315,RED),(940,BLUE),(1565,ORANGE)]:s.line([(x,620),(x,720)],c,5)
s.text(338,645,'H桥输出，共4对线',22,RED)
s.text(965,645,'+5V_LOGIC',23,BLUE,True)
s.text(1585,645,'VSERVO',23,ORANGE,True)
s.block(65,720,500,235,'4×TT马达｜DC 3–9V',['每个电机的两线只接同一个H桥','AO1/AO2 或 BO1/BO2','电机线不接公共地','逐轮低占空比检查方向、启动电流','限PWM不能代替过流/温升验证'],GREEN,size=23)
s.block(690,720,500,235,'STM32板 → PS2接收器',['+5V_LOGIC → 最小系统板5V','核心板3V3 → PS2 VCC','接收器须支持3.3V供电/信号','不要把2S原压接核心板5V/3V3','核对USB与外部5V的电源路径'],BLUE,size=23)
s.block(1315,720,500,235,'1×MG995｜三根线',['红线 → VSERVO','棕/黑 → GND','橙/黄 → SRV_PWM','单独确认启动、动作和保持电流','不经STM32、面包板或细线供电'],ORANGE,size=23)
s.line([(90,1050),(1790,1050)],GND,6)
s.text(90,1003,'GND：电池负极＋两mini的IN−/OUT−＋两DRV＋STM32＋PS2＋MG995，全部共网。',23,GND,True)
s.text(90,1080,'两mini的OUT+彼此不接，也不接VBAT_SW。大电流回路短而宽，逻辑支路独立引回电源分配点。',23,INK)
s.footer('若2S直供时驱动过热、VM过冲或电流超限，须改电机电压/驱动/限流方案，再重新分配电源。')
s.save('02_power_tree')

# 3 — motor channel map, matching current firmware rather than historical PCB front/rear names.
s=Sheet(1880,1400,'③ 新版电机接线｜DRV①管左侧，DRV②管右侧','GPIO对应轮位保持原映射；红板A/B通道重分配。本图是电气展开图，板上实际位置看图①。')
s.block(70,175,430,1045,'同一块STM32最小系统板',['以下按功能展开，不是排针顺序'],BLUE,size=22)
for ref,yy,title,wheels in [('UDRV1',175,'DRV①｜左侧两轮',motors[:2]),('UDRV2',635,'DRV②｜右侧两轮',motors[2:])]:
    s.block(880,yy,420,385,title,['VM=VBAT_SW；全部GND共地'],GREEN,size=22)
    for j,(_,ch,wheel,cn,p1,p2) in enumerate(wheels):
        y=yy+145+j*110
        for n,mcu in [(1,p1),(2,p2)]:
            ry=y+(n-1)*45
            s.pin(500,ry,mcu,left=False,color=BLUE)
            s.pin(880,ry,f'{ch}IN{n}',color=GREEN)
            s.line([(500,ry),(880,ry)],BLUE,3)
            s.text(560,ry-30,f'M_{wheel}_IN{n}',21,BLUE)
        s.block(1530,y-28,285,95,f'JM_{wheel}｜{cn}TT',[],GREEN)
        for n in (1,2):
            ry=y+(n-1)*45
            s.pin(1300,ry,f'{ch}O{n}',left=False,color=GREEN)
            s.line([(1300,ry),(1530,ry)],GREEN,3)
            s.text(1330,ry-28,f'M_{wheel}_OUT{n}',19,GREEN)
            s.circle(1530,ry,4,GREEN,GREEN)
    s.pin(880,yy+350,'STBY/nSLEEP',color=GREEN)
s.pin(500,1140,'PB12',left=False,color=BLUE)
s.line([(500,1140),(785,1140),(785,525),(880,525)],GREEN,3)
s.line([(785,985),(880,985)],GREEN,3);s.circle(785,985,5,GREEN,GREEN)
s.text(540,1100,'DRV_EN',25,GREEN,True)
s.text(920,1080,'REN：DRV_EN → 10kΩ → GND',24,GREEN)
s.text(920,1120,'复位时保持休眠；须核对红板板载使能电路。',22,GRAY)
s.text(70,1250,'电机输出是两根H桥线，均不接GND。旧车个别电机的换线/反号不能直接套用于这辆新车。',24,INK)
s.footer('导线交叉无圆点表示不相连；框边引脚为功能顺序，不能据此画模块封装。')
s.save('03_motor_signals')

# 4 — receiver and single servo; unambiguous custom connector numbering.
s=Sheet(1880,1390,'④ PS2与MG995｜电源、信号和接口针序','仅一个MG995使用PB7；JPS2和JSG1的编号是新载板定义，接收器端按实际丝印配线。')
s.block(80,170,410,390,'STM32最小系统板',[],BLUE)
s.block(1130,170,630,390,'JPS2 → PS2接收器',[],BLUE)
for i,(mcu,net,label,c) in enumerate([('GND','GND','1 GND',GND),('3V3','+3V3','2 VCC（支持3.3V）',BLUE),('PB3','PS2_ATT','3 ATT / CS',BLUE),('PB4','PS2_CLK','4 CLK',BLUE),('PB5','PS2_CMD','5 CMD',BLUE),('PB6','PS2_DAT','6 DAT',BLUE)]):
    y=260+i*48;s.pin(490,y,mcu,left=False,color=c);s.pin(1130,y,label,color=c)
    s.line([(490,y),(1130,y)],c,3);s.text(720,y-31,net,22,c)
s.text(80,590,'PB3/PB4须关闭JTAG并保留SWD；不要只因插头针数相同就直接插接。',24,GRAY)
s.block(80,720,410,300,'同一块STM32',[],BLUE)
s.block(1270,720,490,300,'JSG1 → 单个MG995',[],ORANGE)
s.pin(490,815,'PB7',left=False,color=BLUE);s.pin(1270,815,'3 S：橙/黄信号线',color=BLUE)
s.line([(490,815),(750,815)],BLUE,3)
s.rect(750,793,150,44,BLUE,'white');s.text(767,798,'RS1 220Ω',22,BLUE)
s.line([(900,815),(1270,815)],BLUE,3)
s.text(530,765,'SRV_PWM_MCU',20,BLUE);s.text(995,765,'SRV_PWM',22,BLUE,True)
s.pin(490,950,'GND',left=False,color=GND);s.pin(1270,950,'1 G：棕/黑地线',color=GND)
s.line([(490,950),(1270,950)],GND,3)
s.line([(1010,815),(1010,844)],GND,3)
s.rect(990,844,40,68,GND,'white');s.text(1046,858,'RPD1 10kΩ',21,GND)
s.line([(1010,912),(1010,950)],GND,3)
s.circle(1010,815,5,BLUE,BLUE);s.circle(1010,950,5,GND,GND)
s.pin(1270,883,'2 V：红色电源线',color=ORANGE)
s.block(670,1080,450,100,'mini② OUT+ → VSERVO',[],ORANGE)
s.line([(1120,1120),(1195,1120),(1195,883),(1270,883)],ORANGE,4)
s.text(1260,1060,'CS：470–1000μF/10V＋100nF',23,ORANGE)
s.text(1260,1102,'并在JSG1的V与G之间，注意极性。',22,GRAY)
s.text(80,1220,'PB7为3.3V幅度PWM，需核对MG995输入兼容性；若不兼容，增设电平缓冲并更新原理图。',23,INK)
s.footer('无圆点的线条交叉不连接；初按50Hz、约1500μs中位，脱开负载后再标定MG995行程。')
s.save('04_ps2_servo')

# 5 — distinguish carrier copper from the cables to the four mounted motors.
s=Sheet(1900,1490,'⑤ 整车电机线束｜四轮各接同侧端子，不跨过核心板','车头朝上；车架/车轮位置只表达相对关系，不是用户底盘的测量图。PCB目标80×80mm。')
s.rect(405,200,1090,1070,GRAY,'#f3f6f9',dash=True)
s.text(820,145,'车头 ↑',31,INK,True)
s.rect(550,340,800,800,GREEN,'#eef6f2',width=4)
s.text(775,357,'80×80mm PCB',30,GREEN,True)
s.text(700,406,'下列虚线：板内输出铜线规划',22,GRAY)
s.block(825,470,250,570,'STM32',['最小系统板','','电机动力线','沿两侧出板','','板外线不跨过','核心板上方'],BLUE,size=23)
s.block(610,650,180,220,'DRV① 左',['A → 左前','B → 左后','','输出侧朝左'],GREEN,size=21)
s.block(1110,650,180,220,'DRV② 右',['A → 右前','B → 右后','','输出侧朝右'],GREEN,size=21)
routes=[]
for wheel,cn,left,front,drv,ch,p1,p2 in [
    ('LF','左前',True,True,'UDRV1','A','PB0','PA10'),
    ('LR','左后',True,False,'UDRV1','B','PA6','PA8'),
    ('RF','右前',False,True,'UDRV2','A','PB1','PA11'),
    ('RR','右后',False,False,'UDRV2','B','PA7','PA9')]:
    portx=550 if left else 1350;porty=590 if front else 980
    motorx=65 if left else 1565;motory=440 if front else 1000
    s.block(motorx,motory,270,155,cn+' TT＋车轮',['两根电机引线','避开轮胎与转动件'],GREEN,fill=LIGHT,size=22)
    endx=motorx+270 if left else motorx;endy=motory+76
    middlex=455 if left else 1450
    for off in [-4,4]:
        s.line([(portx,porty+off),(middlex,porty+off),(middlex,endy+off),(endx,endy+off)],GREEN,4)
        outx=610 if left else 1290;turnx=590 if left else 1315
        outy=700 if front else 810
        s.line([(outx,outy+off),(turnx,outy+off),(turnx,porty+off),(portx,porty+off)],GREEN,3,True)
    s.circle(portx,porty,9,GREEN,'white',width=3)
    s.text(portx+(20 if left else -138),porty-42,'JM_'+wheel,24,GREEN,True)
    s.text(346 if left else 1468,porty+20,'两根线',20,GREEN)
    routes.append(dict(wheel=cn,driver=drv,channel=ch,IN1=p1,IN2=p2,
                       connector='JM_'+wheel,edge='左边缘偏前' if left and front else '左边缘偏后' if left else '右边缘偏前' if front else '右边缘偏后',
                       path='驱动AO1/AO2' if ch=='A' else '驱动BO1/BO2',harness='端子1/2→该TT两根线；沿同侧底盘固定'))
s.text(700,1175,'四个端子的开口朝对应板外侧。',25,INK,True)
s.text(510,1230,'实线：板外两根电机线  /  虚线：板内两条输出铜线规划',23,GRAY)
s.text(80,1330,'线束固定在底盘上，保留插拔检修余量；每个电机的两根线成对敷设，避开轮胎、轴和夹点。',24,INK)
s.footer('电机只接同一路H桥的两个输出；四个电机不能共用一根所谓“负极线”。')
s.save('05_chassis_harness')
csvfile('motor_routes.csv',routes)

# Human-facing tables share the same electrical data above.
readme='''# 单MG995小车：PCB布局与接线表

2026-10-27。交付阶段按用户选择：先看清楚的PCB布局图和接线表。

用户已确认：4个TT马达，标识DC 3–9V；2节18650串联；底盘和电机已装好；2块DRV8833红板、1块STM32F103C8T6最小系统板、1个MG995、PS2手柄/接收器、2块标称5V优信电子mini黑板。底盘可用尺寸、孔距及各模块实物尺寸仍未知。

这是一套独立方案，未改另一辆车的图纸或固件。`design.html`汇总五张图、接线表、元件清单与待确认事项，可离线查看；SVG可以继续编辑，CSV可导入表格软件。80×80mm修订将两DRV改为左右布置，并新增整车电机线束图。

## 本版电源决定

普通4.2V满充锂离子电芯组成的2S电池标称7.4V、满电8.4V。电池保护、保险丝、总开关之后的正极命名为`VBAT_SW`，经JBAT进入载板。

- `VBAT_SW`直接分配到两DRV8833的VM；本版没有独立的稳压`VMOTOR`网，DRV的VM端就是电池受控正极。
- mini①只供逻辑：输出`+5V_LOGIC`到最小系统板5V；核心板3V3输出再给支持3.3V的PS2接收器。
- mini②只供单个MG995：输出`VSERVO`约5V，接舵机电源针。舵机不从核心板取电。
- 全车GND共网，但电机、舵机各走短而宽的动力回流。两mini的OUT+不得并联，也不接VBAT_SW。

此分工根据本轮用户提供的TT 3–9V标识提出。TI的DRV8833芯片推荐VM为2.7–10.8V，但不等于任何红板都能承受四TT的启动/负载电流。须确认红板芯片真型号、封装、板载电容耐压、散热和限流；不能用芯片1.5A RMS指标直接给红板定额。8.4V时的TT速度与电流可能高于原5V方案，仍需逐轮和整车验证。PWM降占空比不代替驱动、电池和线束的峰值电流校核。

若直供时出现过流、过热或制动使VM过冲，则需要电机降压/限流或驱动调整，并重画电源树；不能把舵机改接原电池或把两mini并联来补电流。mini黑板的型号、输入范围、输出精度与带载能力尚未确认，“5V”不能说明能带MG995。

## 板框与布局

目标80×80mm、双层FR-4、1.6mm。四角暂留M3孔（Ø3.2mm），从板左上角计中心为(4,4)、(76,4)、(4,76)、(76,76)mm。均为方案参考，不是已核对的底盘尺寸。80×80内的功能区域互不重叠，不等于实物模块、插座、插头、螺丝工具和散热空间已确认放得下。

车头朝图上方。两mini位于板前部，中间纵向放STM32；左DRV①负责左前/左后，右DRV②负责右前/右后。四个2P电机端子分别放在左边缘偏前、左边缘偏后、右边缘偏前、右边缘偏后，开口朝外侧。PS2/MG995接口在前侧，电池入口在后侧。MG995实物安装点尚未提供，若不在车头处则移其接口。

电机线路分两段：板内从DRV的两个H桥输出走到同侧对应2P端子；板外两根线从端子沿同侧底盘接该TT，避开轮胎与传动件并做应力固定。驱动A/B实际输出针位置确定后再优化模块旋转和铜线，不把图中的虚线当成已完成的PCB走线。图⑤专门展示这一线束路径。

USB/SWD需保留插线及工具空间；若插口被JBAT或其它接插件遮挡，应旋转核心板或调整接口，不能为80mm强行挤占。mini采用独立机械固定和短线连接JPWR，不假定黑板四角焊盘能直接插在排针上。JPWR是载板自定义转接接口，不是mini实物焊盘排布。

图中只分配功能区域与网络走向，未定义排母间距、真实封装、铜层、走线宽度、过孔、覆铜和热设计；没有Gerber，不能下单。实际线宽和连接器额定需按实测启动/短时堵转电流计算，不能直接沿用旧V1/V2的线宽。

## 接口与电机通道

所有表中的MCU脚名是GPIO名称，DRV脚名是模块丝印功能。它们不是模块焊盘编号。自定义载板连接器针序如下：

| 接口 | 针序 | 用途 |
|---|---|---|
| JBAT | 1 VBAT_SW；2 GND | 保护/保险/总开关之后的电池入口；不是充电口 |
| JPWR_L | 1到mini① IN+；2到IN−；3由OUT+返回；4由OUT−返回 | 第3针为+5V_LOGIC |
| JPWR_S | 1到mini② IN+；2到IN−；3由OUT+返回；4由OUT−返回 | 第3针为VSERVO |
| JM_LR/RR/LF/RF | 1 OUT1；2 OUT2 | 分别去左后/右后/左前/右前电机 |
| JPS2 | 1 GND；2 +3V3；3 ATT；4 CLK；5 CMD；6 DAT | 接收器端必须按丝印转接，不是原生插头针序 |
| JSG1 | 1 GND；2 VSERVO；3 SRV_PWM | G/V/S；确定插接方向与单触点电流能力 |

| 电机 | 驱动通道 | IN1来自MCU | IN2来自MCU | 输出接线 |
|---|---|---|---|---|
| 左前 LF | 左DRV① A | PB0 | PA10 | AO1→JM_LF.1；AO2→JM_LF.2 |
| 左后 LR | 左DRV① B | PA6 | PA8 | BO1→JM_LR.1；BO2→JM_LR.2 |
| 右前 RF | 右DRV② A | PB1 | PA11 | AO1→JM_RF.1；AO2→JM_RF.2 |
| 右后 RR | 右DRV② B | PA7 | PA9 | BO1→JM_RR.1；BO2→JM_RR.2 |

两DRV的STBY/nSLEEP接PB12（DRV_EN）。MCU GPIO到车轮的对应关系仍来自现行`CRTC2026_L1_Fast_Checked/Core/Src/robot.c`；本次把红板分为左右两块，改变了哪一红板的A/B通道连接该轮。须按此新表接线，不能照旧版“DRV①后轮、DRV②前轮”的表。此调整本身不需要改GPIO到轮位的软件映射，固件没有在本轮修改；实际转向和机构依旧需逐轮校准。

PS2：PB3→ATT/CS，PB4→CLK，PB5→CMD，PB6←DAT；PB3/PB4须关闭JTAG保留SWD。先确认本套接收器支持3.3V供电与信号。不能仅把VCC改成5V就默认DAT可直接接MCU；若型号要求5V，需按其输出电平设计转换。

单MG995：PB7/TIM4_CH2→220Ω→SRV_PWM→JSG1.3；信号端预留10kΩ到GND。PB7是3.3V幅度，需要核对实物输入兼容性，必要时增加缓冲。初始约50Hz、1500μs，脱开负载后标定中位/方向/行程；旧SG90的600–2000μs或其它极限不能作为MG995行程。下拉不保证舵机“无力”，断动力需电源开关。

## 补充元件与实物核对

- 各电源入口及DRV就近储能/去耦，初值见BOM；电池侧电解≥16V、100nF≥25V。舵机和逻辑5V侧电解≥10V。增加电容不代表电源电流能力变大；需核对mini允许的输出电容/浪涌及瞬态稳定性。
- 电源和马达使用可靠端子/焊接线束；按实际峰值电流选连接器、线径和保险。普通排针/杜邦线不作为全车动力总路。MG995插头、电线和单触点也要核算。
- 所有GND都接地，动力回路不能借核心板、面包板或信号线回流。电机两输出线均不接GND。
- 保留SWD和USB通道；使用外部5V时先核对核心板USB电源路径，不默认下载器/USB/外部5V可同时供电。
- 保险、开关及反接/欠压保护在外部电源线束中选型并确认。本图未画出具体保护器件电路，不能认为载板已自带这些功能。若用于CRTC比赛，依据适用组别及当前规则补齐官方遥控断电路径，本文不作参赛合规结论。

## 上电验证顺序

1. 核对红板、mini、核心板和接收器丝印与规格；量模块排距/针距/板厚/孔距，量底盘可用长宽和支柱高度。
2. 全部断电并拆下可拔模块，检查正负极、跨电源误连及装配方向；通过电源模块或保护二极管的测量不能只凭蜂鸣声判断短路。
3. 两mini先单独空载量输出，再做受控负载测试；未确认5V及带载能力前不接MG995和核心板。
4. 先上逻辑电，核对5V/3.3V、下载和PS2；两DRV保持休眠，舵机动力断开。
5. 抬起车轮，逐轮低占空比测试方向、启动/运行电流、VM瞬态与驱动温升，再测试四轮组合；不要用长时间堵转作普通验收。
6. MG995先脱开负载找中位，再逐步带载，测VSERVO压降及电流；最后整车联合验证复位/掉线/断电动作和温升。

## 依据与限制

- [TI DRV8833数据手册](https://www.ti.com/lit/ds/symlink/drv8833.pdf)：VM范围、封装相关电流、去耦及布局要求。芯片额定不等同红板额定。
- [Soldered 109042 MG995规格页（Mouser托管）](https://www.mouser.com/catalog/specsheets/Soldered_109042.pdf)：该供应商型号标注4.8–6.6V；不据此认定用户实物的电流或控制脉宽。
- 用户本轮确认的TT标识和2S配置；另一聊天“设计麦轮小车接线”的现行引脚表。

本包仅通过数据一致性与图文件检查，不是EDA ERC/DRC，不是实车电气、热或机械验证。
'''
(ROOT/'README.md').write_text(readme,encoding='utf-8')

bom=[
    ('UMCU','STM32F103C8T6最小系统板','1','现有','5V供电；实物针序/排距待量'),
    ('UDRV1/2','DRV8833红板','2','现有','VM暂按2S直供；耐压/电流/散热待确认'),
    ('BUCK_L/S','优信电子5V mini黑板','2','现有','分别供逻辑、MG995；输入范围/输出电流待查'),
    ('PS2','手柄与接收器','1套','现有','接收器3.3V供电/信号兼容性待确认'),
    ('MG995','单舵机','1','现有','5V独立支路；电流和行程实测'),
    ('MOTOR','TT马达DC 3–9V','4','现有','底盘已装；启动/运行电流未知'),
    ('REN/RPD1','10kΩ电阻','2','补充','驱动使能/舵机信号下拉，核对板载电路'),
    ('RS1','220Ω电阻','1','补充','舵机信号串联初值'),
    ('CIN/CM1/CM2','220–470μF，≥16V电解','3','补充/预留','电池入口及两DRV旁；容量初值'),
    ('CL','47–100μF，≥10V电解','1','补充/预留','逻辑5V旁'),
    ('CS','470–1000μF，≥10V电解','1','补充/预留','MG995接口旁'),
    ('CIN_HF/CM1_HF/CM2_HF','100nF，≥25V','3','补充','电池网高频去耦'),
    ('CL_HF/CS_HF/CPS2','100nF，≥10V','3','补充','逻辑/舵机/PS2旁'),
    ('JBAT/JPWR/JM','电源/电机端子、短动力线','按图','补充','按峰值电流选型；JPWR不是mini焊盘封装'),
    ('SOCKET','模块排母及机械固定','按实物','补充','未确认排距；黑板不靠焊盘受力'),
    ('PROTECTION','电池保护、保险、总开关与适用的遥控切电','按实际','核实/补充','置于JBAT之前；额定未知，不指定保险安培数'),
]
csvfile('bom.csv',[dict(ref=a,item=b,quantity=c,status=d,note=e) for a,b,c,d,e in bom])
csvfile('layout_zones.csv',[dict(ref=ref,x_mm=x,y_mm=y,w_mm=w,h_mm=h,note=note) for ref,x,y,w,h,note in zones])

# Assertions are narrowly named logical checks, never presented as electrical proof.
assert len({(p['ref'],p['pin']) for p in pins})==len(pins)
assert len([p for p in pins if p['ref']=='UMCU' and p['pin']=='PB7'])==1
assert {p['net'] for p in pins if p['ref']=='JSG1'}=={'GND','VSERVO','SRV_PWM'}
assert all(next(p['net'] for p in pins if p['ref']==ref and p['pin']=='VM')=='VBAT_SW' for ref in ['UDRV1','UDRV2'])
assert next(p['net'] for p in pins if p['ref']=='JPWR_L' and p['pin']=='3')!=next(p['net'] for p in pins if p['ref']=='JPWR_S' and p['pin']=='3')
assert len(motors)==4 and len([p for p in pins if p['ref'].startswith('JM_')])==8
assert {wheel:(p1,p2) for ref,ch,wheel,cn,p1,p2 in motors}=={'LR':('PA6','PA8'),'RR':('PA7','PA9'),'LF':('PB0','PA10'),'RF':('PB1','PA11')}
assert {m[2] for m in motors if m[0]=='UDRV1'}=={'LF','LR'}
assert {m[2] for m in motors if m[0]=='UDRV2'}=={'RF','RR'}
for ref,x,y,w,h,note in zones:assert 0<=x<x+w<=80 and 0<=y<y+h<=80,ref
for i,(ref,x,y,w,h,note) in enumerate(zones):
    for ref2,x2,y2,w2,h2,note2 in zones[i+1:]:
        assert not (max(x,x2)<min(x+w,x2+w2) and max(y,y2)<min(y+h,y2+h2)),(ref,ref2)
for k,v in groups.items():assert len(v)>=2,(k,v)
for ref in ['UMCU','UDRV1','UDRV2','JPS2','JSG1','JPWR_L','JPWR_S']:
    assert any(p['ref']==ref and p['net']=='GND' for p in pins),ref
files=['01_pcb_layout','02_power_tree','03_motor_signals','04_ps2_servo','05_chassis_harness']
for name in files:ET.parse(ROOT/(name+'.svg'))
report=dict(status='logical-data-and-SVG-check-passed',board_target_mm=[80,80],terminals=len(pins),nets=len(groups),motor_channels=4,servo_channels=1,
            checks=['unique component terminals','four motors and one servo','motor VM tied to VBAT_SW','two buck OUT+ nets distinct','all module grounds present','five SVG files parse','GPIO to wheel mapping preserved','each driver serves one side','functional zones within 80x80 and nonoverlapping'],
            limitations=['no EDA ERC/DRC','no footprint or actual connector validation','no routed PCB or Gerber','no physical/electrical/thermal validation'])
(ROOT/'logical_check.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')

# Full pin table in Markdown and offline HTML.
intro='# 引脚接线表｜80×80mm单MG995小车\n\n新版：DRV①在左侧管左前/左后，DRV②在右侧管右前/右后；红板A/B重新分配，但MCU GPIO到车轮映射保持原关系。电机端子左右各两个，向对应轮位出线。\n\n功能脚名不代表模块焊盘序号。JBAT/JPWR/JM/JPS2/JSG1的数字是本设计自定义连接器编号。\n\n'
md=intro
for ref in dict.fromkeys(p['ref'] for p in pins):
    md+=f'## {ref}\n\n| 引脚 | 网络 | 说明 |\n|---|---|---|\n'
    for p in pins:
        if p['ref']==ref:md+=f"| {p['pin']} | {p['net']} | {p['note']} |\n"
    md+='\n'
(ROOT/'接线表.md').write_text(md,encoding='utf-8')
def htable(rows):
    cols=list(rows[0]);return '<table><thead><tr>'+''.join('<th>'+html.escape(x)+'</th>' for x in cols)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(r[c]))+'</td>' for c in cols)+'</tr>' for r in rows)+'</tbody></table>'
figs=''.join('<figure id="fig'+str(i)+'"><img alt="'+html.escape(name)+'" src="data:image/png;base64,'+base64.b64encode((ROOT/(name+'.png')).read_bytes()).decode()+'"><figcaption><a href="'+name+'.svg">可编辑SVG</a> · <a href="'+name+'.png">PNG原图</a></figcaption></figure>' for i,name in enumerate(files,1))
page='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>单MG995小车 PCB布局与接线表</title><style>
body{margin:0;background:#f3f6f9;color:#203444;font:18px/1.8 'Microsoft YaHei',sans-serif}main{max-width:1440px;margin:auto;padding:28px}h1{font-size:31px}a{color:#246ba0}figure{margin:30px 0;background:white;padding:8px}img{width:100%;height:auto}figcaption{font-size:15px}table{border-collapse:collapse;width:100%;font-size:15px;background:white}th,td{border:1px solid #c8d2dc;padding:8px;text-align:left;overflow-wrap:anywhere}.notice{background:#fff5e9;border-left:5px solid #b46b1b;padding:16px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:white;padding:24px;font:16px/1.9 'Microsoft YaHei',sans-serif}@media print{figure{break-inside:avoid}body{background:white}main{padding:0}}
</style><main><h1>80×80mm单MG995小车：左右DRV布局与接线表</h1><p>4×TT（用户标识DC 3–9V）＋2×DRV8833红板＋STM32F103C8T6＋1×MG995＋PS2＋2×5V mini，电池为2节18650串联。</p><p class="notice">本轮改为80×80mm目标板框，两DRV左右分置，四电机端子朝对应侧。红板A/B通道已重分配，MCU引脚对应轮位保持原映射。实物封装、底盘孔距、功率与瞬态未验证，未完成布线、ERC/DRC，不可直接下单。</p><p><a href="#fig1">80×80布局</a> · <a href="#fig5">整车电机线怎么走</a> · <a href="#fig2">电源树</a> · <a href="#fig3">新版四电机接线</a> · <a href="#fig4">PS2与舵机</a> · <a href="#pins">接线表</a> · <a href="#notes">设计说明</a></p>'''
page+=figs+'<h2 id="pins">逐引脚接线表</h2>'+htable(pins)+'<h2>补充元件与已有模块</h2>'+htable([dict(ref=a,item=b,quantity=c,status=d,note=e) for a,b,c,d,e in bom])
page+='<h2 id="notes">完整说明与验证边界</h2><pre>'+html.escape(readme)+'</pre><p><a href="https://www.ti.com/lit/ds/symlink/drv8833.pdf">TI DRV8833数据手册</a> · <a href="https://www.mouser.com/catalog/specsheets/Soldered_109042.pdf">Soldered MG995规格页</a></p></main></html>'
(ROOT/'design.html').write_text(page,encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
print('Generated 5 PNG + 5 SVG, offline HTML, README, wiring and layout tables, motor_routes.csv.')
