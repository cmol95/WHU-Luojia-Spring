"""《又到珞珈春》地点题字。编辑源为 docs/地标题字.csv，首末两帧均包含。
按影片有效画幅在最后的调色、颗粒之后合成。只取地点出现的片段，避免重复压缩。
"""
from dataclasses import dataclass
from functools import lru_cache
from PIL import ImageFont, ImageDraw, Image
from timeline import ROOT, CUTS, FPS, TOTAL, shot, tc
from pathlib import Path
import csv,cv2,numpy as np
TABLE=ROOT/'docs'/'地标题字.csv'
FACE=ROOT/'assets'/'fonts'/'SourceHanSerifCN'
def smooth(t):
    t=min(max(0.,t),1.)
    return t*t*(3.-2.*t)
@dataclass(frozen=True)
class Location:
    start:int
    end:int
    name:str
    note:str
    pos:str='左下'
    ink:str='白'
    @property
    def length(self):return self.end-self.start
    def span(self,n):return self.start<=n<self.end
    def lines(self,n):
        if '|' not in self.note:return self.name,self.note
        covers=[c for c in CUTS if self.span(c.start) or c.start<=self.start<c.end]
        states=self.note.split('|')
        if len(states)!=len(covers):raise ValueError('四季段需逐镜注明季节')
        j=next(j for j,c in enumerate(covers)if c.start<=n<c.end)
        return self.name+' · '+states[j],''
def edit(path=TABLE):
    items=[];stop=0
    with Path(path).open('r',encoding='utf-8-sig',newline='') as stream:
        r=csv.reader(stream)
        next(r)
        for a,b,c,d,title,note,pos,ink in r:
            x=shot(a);y=shot(c);u=x.start+int(b)-1;v=y.start+int(d)
            entry=Location(u,v,title,note,pos,ink)
            assert title and 1<=int(b)<=x.frames and 1<=int(d)<=y.frames
            assert pos in ('左下','左上','右下','右上','中下','左中下','左中') and ink in ('白','墨')
            assert stop<=u<v and entry.length>=36 and v<=shot(52).end-32
            assert not (u<shot(2).end and v>shot(2).start),'片名时段请留空'
            stop=v;items.append(entry)
    return tuple(items)
LOCATIONS=edit()
MAP={n:t for t in LOCATIONS for n in range(t.start,t.end)}
def active(c):return any(c.start<t.end and c.end>t.start for t in LOCATIONS)
@lru_cache(maxsize=32)
def font(px,medium=False):
    return ImageFont.truetype(str(FACE/('SourceHanSerifCN-'+('Medium' if medium else 'SemiBold')+'.otf')),px)
def pen(s,size,spacing,small=False):
    # Subpixel tracking and optical centres using original glyphs at 4×.
    k=4;f=font(round(k*size),small);sp=k*spacing
    w=sum(f.getlength(c) for c in s)+sp*(len(s)-1)
    canvas=Image.new('L',(round(w)+32,round(k*size*1.88)));d=ImageDraw.Draw(canvas)
    u=16
    for c in s:
        d.text((u,round(k*size*1.285)),c,font=f,anchor='ls',fill=255,stroke_width=round(k*size*.0075))
        u+=f.getlength(c)+sp
    canvas=canvas.crop(canvas.getbbox())
    return (np.array(canvas.resize((round(canvas.width/k),round(canvas.height/k)),Image.Resampling.LANCZOS),dtype='float32')/255.)
@lru_cache(maxsize=112)
def dyes(word,size,spacing,small,unit):
    a=pen(word,size*unit,spacing*unit,small)
    margin=round(38*unit);h,w=a.shape
    a=np.pad(a,margin)
    broad=cv2.GaussianBlur(a,(0,0),max(.48,4.9*unit))
    medium=cv2.GaussianBlur(a,(0,0),max(.45,1.69*unit))
    fine=cv2.GaussianBlur(a,(0,0),max(.40,.774*unit))
    outline=np.roll(np.minimum(.89,.792*medium+.513*broad+.376*fine),round(1.35*unit),axis=0)
    return a,outline,h,w,margin
def place(img,c,f,style=None):
    n=c.start+f-1;t=style or MAP.get(n)
    if not t:return img
    main,sub=t.lines(n)
    height,width=img.shape[:2];u=width/1920.
    delay=min(5,max(2,round(t.length*.063)));fin=min(13,round(t.length*.164));fout=min(16,round(t.length*.186))
    appear=n-t.start;exit=t.end-1-n
    def strength(aux=0):
        return smooth((appear-delay*aux)/fin)*smooth(exit/fout)
    opacity=strength()
    if opacity<=0:return img
    # The text shares a left edge. The small second line is set in a quieter weight.
    # Keep the full eight-character inscription to the left of the approaching
    # gate pillar and above the student's face throughout the tracking shot.
    compact=t.pos=='左中' and len(main)>=8
    items=[dyes(main,37. if compact else 44 if len(main)<8 else 41,
                2.56 if compact else 5.6 if len(main)<6 else 4.25,False,u)]
    if sub:items.append(dyes(sub,25.,2.66,True,u))
    linegap=round(15.5*u)
    large=items[0][2];total=large+(items[1][2]+linegap if sub else 0)
    maxw=max(i[3] for i in items)
    base=round((98 if compact else 112)*u)
    if t.pos[0]=='右':base=width-round(112*u)-maxw
    if t.pos[0]=='中':base=(width-maxw)//2
    y=height-round(64*u)-total if t.pos[-1]=='下' else round(66*u)
    if t.pos=='左中下':y-=round(120*u)
    if t.pos=='左中':y=round(334*u)-total//2
    # Feathered attenuation follows the lettering within the active image only.
    # A single envelope across the whole cue prevents exposure pumping.
    dark=t.ink=='墨'
    puff=.3 if len(items)==2 else .27
    soften(img,base,y,maxw,total,u,opacity*(.10 if dark else puff),dark)
    for i,(a,shadow,h,w,b) in enumerate(items):
        op=strength(i)
        if op<=0:continue
        r=base-b+round(1.7*i*u)
        if t.pos[0]=='右':r=base-b+maxw-w
        if t.pos[0]=='中':r=base-b+(maxw-w)//2
        y0=y-b+((large+linegap) if i else 0)
        dy=(1-smooth((appear-i*delay)/max(10,fin+3)))*4.*u
        ip=int(dy);subp=dy-ip
        if subp>.004:
            a=(1.-subp)*a+subp*np.roll(a,1,axis=0)
            shadow=(1.-subp)*shadow+subp*np.roll(shadow,1,axis=0)
        y0+=ip
        patch=img[y0:y0+a.shape[0],r:r+a.shape[1]]
        assert patch.shape[:2]==a.shape,(c.id,f,r,y0,a.shape)
        ink=(np.float32([48,46,34]) if dark else np.float32([222,241,252] if i else [234,249,255]))
        sh=(np.float32([239,248,254]) if dark else np.float32([13,17,13]))
        op0=(op*shadow*(.483 if dark else .946))[...,None]
        op1=(op*a*.987)[...,None]
        col=patch.astype('float32')*(1-op0)+sh*op0
        patch[:]=np.clip(col*(1-op1)+ink*op1+.5,0,255).astype('uint8')
    return img
@lru_cache(maxsize=112)
def taper(w,h,u):
    dx,dy=round(161*u),round(85*u)
    x=np.arange(-dx,w+dx,dtype='float32')
    y=np.arange(-dy,h+dy,dtype='float32')
    gx=np.maximum(0.,np.abs((x-w*.5))-w*.297)/(dx+.203*w)
    gy=np.maximum(0.,np.abs((y-h*.5))-h*.336)/(dy+.164*h)
    return np.maximum(0.,1.-gy[:,None]**2-gx[None,:]**2)**3,dx,dy
def soften(img,x,y,w,h,u,amp,dark):
    k,dx,dy=taper(w,h,u)
    a,b=x-dx,y-dy;hh,ww=img.shape[:2]
    xx,yy=max(0,a),max(0,b);x1,y1=min(ww,a+k.shape[1]),min(hh,b+k.shape[0])
    patch=img[yy:y1,xx:x1]
    mask=amp*k[yy-b:y1-b,xx-a:x1-a,None]
    shade=np.float32([254,250,240] if dark else [18,18,13])
    patch[:]=(patch*(1.-mask)+shade*mask+.5).astype('uint8')
def srt(dest):
    def t(n):
        s,ms=divmod(round(n*1000/FPS),1000);m,s=divmod(s,60)
        return f'{m//60:02d}:{m%60:02d}:{s:02d},{ms:03d}'
    segments=[]
    for a in LOCATIONS:
        start=a.start
        for n in range(a.start+1,a.end+1):
            if n==a.end or a.lines(n)!=a.lines(start):
                txt='\n'.join(x for x in a.lines(start) if x)
                segments.append(f'{len(segments)+1}\n{t(start)} --> {t(n)}\n{txt}\n')
                start=n
    Path(dest).write_text('\n'.join(segments),'utf-8-sig')
    return len(segments)
if __name__=='__main__':
    print(len(LOCATIONS),'处地标题字',sum(map(active,CUTS)),'镜',srt(ROOT/'docs'/'又到珞珈春_地点.srt'),'段外挂字幕')
