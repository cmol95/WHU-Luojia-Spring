"""Frame-accurate editorial master. Indices within a shot start at 1. Intervals in the edit are zero-based, half-open."""
from pathlib import Path
from dataclasses import dataclass
import re,csv,json,sys
ROOT=Path(__file__).resolve().parent.parent
FPS=24
CUE="""96 06:00 lake 外 初落·花瓣打破倒影
120 06:00 atlas 外 晨雾里的狮子山·题字
84 06:00 lake 外 第一线水光穿过桥墩
72 06:00 lake 外 凌波门的清晨
96 07:30 gate 外 八一路·牌楼下的早课
72 07:30 hall 内 热干面·早餐袋
72 07:30 gate 外 珞珈山路的坡
72 07:30 hill 内 植物在宿舍内窗台
84 07:30 hill 外 车铃穿过树荫
60 07:30 hill 外 车辙带起落花
72 09:00 hill 外 逆光·花萼和水珠
72 09:00 hill 外 樱花大道
60 09:00 hill 外 同伴举起手机
72 09:00 hill 外 倒影里的花枝
72 09:00 hill 外 收起透明雨伞
72 09:00 hill 内 从朱窗看出去
72 09:00 hill 外 斋舍沿狮子山展开
360 09:00 pilot 外 百步梯·从樱花大道走到樱顶
60 10:30 hill 外 孔雀蓝·塔楼侧光
84 10:30 hill 内 进入老图书馆
84 10:30 hill 内 高窗下的长桌
72 10:30 hill 外 老文学院与樱顶平台
72 10:30 hill 内 抱书穿过拱券
60 10:30 athletic 外 宋卿体育馆
72 12:00 hall 内 食堂的午高峰
60 12:00 hall 内 桌上热食
72 12:00 green 外 桂园的树荫与自行车
72 12:00 hill 内 樱园宿舍·朝向内院的窗
60 12:00 room 内 课表旁的空教室
84 15:00 west 外 万林悬挑下的坡
72 15:00 west 内 万林·天光与展厅
72 15:00 west 外 图书馆前的学生
96 15:00 room 内 穿堂风翻开书页
84 15:00 room 内 一片花瓣落在笔记本
84 15:00 green 外 十八栋·春日的山径
84 15:00 atlas 外 山与湖
84 15:00 north 外 工学部的午后
72 15:00 athletic 外 老理学院的远影
72 17:00 athletic 外 跑道的起伏
84 17:00 athletic 外 九一二操场和行政楼
60 17:00 athletic 外 水瓶旁的加油声
72 17:00 athletic 外 逆光中的同伴
84 18:30 lake 外 东湖晚霞
72 18:30 lake 外 把脚悬在湖上
84 19:30 room 内 图书馆窗前睡着了
72 19:30 hill 外 斋舍亮灯
48 追忆 season 外 春·湿阶
48 追忆 season 外 夏·蝉和骤雨
48 追忆 season 外 秋·金桂与红枫
48 追忆 season 外 冬·青瓦薄雪
48 追忆 season 外 又回到春天
228 18:30 lake 外 栈桥尽头·同框的山水
72 片尾 end 字 后来走过很多地方，还是会想起珞珈山的春天。"""
@dataclass(frozen=True)
class Shot:
    number:int
    frames:int
    hour:str
    unit:str
    location:str
    label:str
    start:int
    @property
    def id(self):return f'S{self.number:02d}'
    @property
    def end(self):return self.start+self.frames
    @property
    def seconds(self):return self.frames/FPS
    @property
    def slug(self):return f'{self.id} · {self.label}'
    @property
    def file(self):return ROOT/'shots'/(self.id+'.blend')
def parse():
    start=0
    for i,line in enumerate(CUE.splitlines()):
        frames,hour,unit,location,label=line.split(maxsplit=4)
        yield Shot(i+1,int(frames),hour,unit,location,label,start)
        start+=int(frames)
CUTS=tuple(parse())
SHOTS=CUTS[:-1]
END=CUTS[-1]
WORDS=END.label
TOTAL=END.end
def shot(num):
    return CUTS[int(str(num).upper().lstrip('S'))-1]
def select(spec):
    if spec in ('all','film',None):return list(SHOTS)
    found=set()
    for group in spec.split(','):
        if re.fullmatch(r'[Ss]?\d+',group):found.add(shot(group))
        elif re.fullmatch(r'[Ss]?\d+[-:][Ss]?\d+',group):
            a,b=(shot(s).number for s in re.split('[-:]',group))
            found.update(CUTS[a-1:b])
        elif group in {s.unit for s in SHOTS}:found.update(s for s in SHOTS if s.unit==group)
        else:raise ValueError('镜号或场景分区无效 '+group)
    return sorted(found,key=lambda s:s.start)
def tc(n):
    t,f=divmod(n,FPS);m,s=divmod(t,60)
    return f'{m//60:02d}:{m%60:02d}:{s:02d}:{f:02d}'
def write():
    dest=ROOT/'docs';dest.mkdir(exist_ok=True)
    with (dest/'分镜表.csv').open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out);writer.writerow(['号','景别环境','故事时间','时码入','时码出（不含）','秒','帧数','分区','内容'])
        for c in CUTS:writer.writerow([c.id,c.location,c.hour,tc(c.start),tc(c.end),c.seconds,c.frames,c.unit,c.label])
    rows=['# 又到珞珈春　分镜表','','24 帧每秒。表内时码从零开始，每个 Blender 镜头内从第 1 帧开始。','',
          '| 镜号 | 时间 | 位置 | 画面 | 时码入 | 时长 |','|---|---|---|---|---|---|']
    for s in CUTS:rows.append(f'| {s.id} | {s.hour} | {s.location} | {s.label} | {tc(s.start)} | {s.seconds:g} 秒 |')
    inner=sum(s.frames for s in SHOTS if s.location=='内')
    rows+=['',f'画面 {END.start/FPS:g} 秒。其中室内 {inner/FPS:g} 秒，占 {inner/END.start:.1%}。尾字 {END.seconds:g} 秒。四季共用相同相机，S47 至 S51 共 10 秒。']
    (dest/'分镜表.md').write_text('\n'.join(rows)+'\n',encoding='utf8')
    (dest/'cut.json').write_text(json.dumps([s.__dict__|dict(id=s.id,end=s.end) for s in CUTS],ensure_ascii=False,indent=2),encoding='utf8')
    print(rows[-1])
assert TOTAL==4320 and shot('S18').start==1320
if __name__=='__main__':write()
