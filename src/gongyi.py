"""Rebuilt engineering hall. South facade on +X, looking out towards -Y.
Reference grid in north_cameras.json. A southern podium bridges a full lower level.
"""
from geo import *
import ornament as o,mats
from functools import lru_cache
from types import SimpleNamespace
NORTH=json.loads((ROOT/'reference/geography/north_cameras.json').read_text('utf8'))
D=SimpleNamespace(**NORTH['dimensions'])
M=Matrix(NORTH['axes']);PT=M.translation;A=M.to_euler().z
def p(x=0,y=0,z=0):return M@v(x,y,z)
LOW=-D.level
S=[D.base_sill-D.lower,D.base_sill,D.base_sill+D.lower,D.base_sill+D.lower+D.mid,D.base_sill+D.lower+2*D.mid]
BELT=S[2]-.075
PAR=S[-1]+D.top+1.147
TINT=('c5c1ad',.53)
GRAY=('959898',.523)
FACE=('dfdcd3',.528,.008)
BASALT=('88888a',.624,.027)
LIP=('a3a49e',.472,.146)
SEAM=('676766',.59,.035)
STEEL=('3d4749',.347,.568)
DOOR=('4b5051',.286,.412)
JOINT=('282b29',.594)
NIGHT=('202326',.486)
JAMB=('b4b4ab',.579)
SLATE=('696e70',.472,.385)
ZINC=('8d9393',.347,.576)
WALL=('c5c2b9',.651)
LIGHTWELL=('565856',.68)
CEIL=('efece8',.668)
@lru_cache(None)
def honed(c):
    m,n=mats.make('工一 / 细砂石材 '+c,c)
    co=n.coord()
    h=n.split(co)[2]
    grains=n.noise(co,254,2,.72)
    patch=n.noise(n.scale(co,(1.,1.,.39)),1.7,4,.49)
    pores=n.noise(co,62.,3,.595)
    tone=n.mix(('908981' if c=='e7e3d9' else '615d58'),c,n.ramp(pores,.212,.692,.693,.982))
    white=n.mix(tone,'766f61',n.ramp(patch,.431,.837,0,.17))
    n.output(n.pbr(white,n.ramp(pores,.184,.681,.386,.609),.025,nrm=n.bump(grains,.00027,.49)))
    return m
@lru_cache(None)
def pane(clear=False):
    m,n=mats.make('松园 / '+('大厅' if clear else '教室')+'中空夹层','364a55')
    co=n.coord();wave=n.noise(n.scale(co,(.73,.842,1.142)),.764,2,.394)
    base=n.pbr('142335' if not clear else '283439',.045,.311,nrm=n.bump(wave,.0023,.392),**{'Coat Weight':.495,'Coat Roughness':.047})
    tr=n.shader('BsdfTransparent',Color='d5e1e4' if not clear else 'e9efef')
    n.output(n.blend(base,tr,.728 if clear else .627))
    return m
def cladding(g,mat,x0,x1,y,z0,z1,holes=(),dx=1.068,dz=.714,depth=.312,seed=23):
    r=random.Random(int(seed+1801*x1-319*y))
    o.panel(g,SEAM,x0,x1,y+.048,z0,z1,holes,depth)
    count=max(1,round((z1-z0)/dz));wide=max(1,round((x1-x0)/dx))
    ax=(x1-x0)/wide;az=(z1-z0)/count
    for j in range(count):
        z=z0+j*az
        checks=sorted([h for h in holes if h[2]<z+az and h[3]>z])
        for i in range(wide):
            a=x0+i*ax;l=[(a,a+ax,z,z+az)]
            for x,u,lo,hi in checks:
                if x>=a+ax or u<=a:continue
                after=[]
                for left,right,b,t in l:
                    if left>=u or right<=x or lo>=t or hi<=b:
                        after.append((left,right,b,t));continue
                    if left<x:after.append((left,x,b,t))
                    if right>u:after.append((u,right,b,t))
                    if lo>b:after.append((max(left,x),min(right,u),b,lo))
                    if hi<t:after.append((max(left,x),min(right,u),hi,t))
                l=after
            tint=r.choice([mat,mat,mat,('tint',mat,.979),('tint',mat,1.024),('tint',mat,.943),('tint',mat,1.042)])
            for x,u,b,t in l:
                if u-x>.011 and t-b>.011:g.block(tint,x+.0042,u-.0042,y+r.uniform(-.0018,.0018),y+.058,b+.0042,t-.0042)
def glazing(g,x,y,z,w,h,frames=2,mid=None,metal=STEEL,clear=False,wide=.081,bar=.081):
    g.face(pane(clear),[(x-w*.5,y+.019,z),(x+w*.5,y+.019,z),(x+w*.5,y+.019,z+h),(x-w*.5,y+.019,z+h)])
    o.framed(g,metal,(x,y,z+.5*h),(w,h),wide,.113)
    for k in range(1,frames):
        g.box(metal,(x+w*(k/frames-.5),y-.004,z+.5*h),(bar,.137,h-.014))
    if mid:
        for height in mid:g.box(metal,(x,y,z+height),(w,.122,bar))
def window(g,x,y,z,w,h,mixkey,side=1,detail=True):
    r=random.Random(int(mixkey))
    face=y+.202
    g.box(LIP,(x,y-.052,z+h+.034),(w+.197,.227,.104))
    g.box(JAMB,(x,y+.099,z-.012),(w+.103,.323,.068))
    g.box(GRAY,(x,y+.216,z+h-.023),(w+.051,.283,.053))
    for sg in [-1,1]:
        g.box(JAMB,(x+sg*(w*.5+.006),y+.142,z+h*.5),(.073,.325,h+.052))
    glazing(g,x,face,z,w,h,1,[.763],wide=.071,bar=.091)
    pole=x+side*w*.205
    g.box(STEEL,(pole,face,z+h*.5),(.08,.138,h))
    g.box(STEEL,(x+side*w*.333,face,z+.436),(.065,.101,.757))
    if not detail:
        g.box(NIGHT,(x,y+1.122,z+.5*h),(w+1.22,.103,h+.865));return
    g.box(STEEL,(x-side*w*.111,face+.026,z+1.724),(.042,.071,h-.807))
    if r.random()<.749:
        off=r.choice([-1,1]);rw=w*r.uniform(.097,.544)
        row=[]
        for h0 in [-.264,.226,1.027,h+.266]:
            row.append([v(x+off*(w*.5-j*rw/39),face+.259+.039*cos(j*1.77)+.016*sin(j+h0),z+h0-.034*cos(j*.628))for j in range(40)])
        g.grid(r.choice([('aaa699',.715),('cdc2ac',.741),('979892',.728)]),row)
    if r.random()<.693:
        for j in range(2):
            g.box(WALL,(x,face+1.18+2.82*j,z-.514),(w-.176,.751,.052))
            for k in [-1,0,1]:
                g.box(('87725f',.627),(x+k*.731,face+1.559+j*2.82,z-.204),(.462,.066,.437))
    if r.random()<.384:
        g.box(('light','fff6dc',r.choice([1.62,1.91,3.25])),(x,y+3.975,z+h+.423),(1.24,.091,.043))
def ribbon(g,x0,x1,y,lower,top,bays,clear=False,detail=1):
    w=(x1-x0)/bays
    for i in range(bays):
        x=x0+(i+.5)*w
        glazing(g,x,y+.13,lower,w,top-lower,2 if w>2.4 else 1,[max(.55,(top-lower)*.678)])
        a=x-w*.5
        g.box(STEEL,(a,y,(lower+top)/2),(.158,.489,top-lower))
        if detail:
            g.box(SLATE,(a,y-.228,(lower+top)/2),(.256,.132,top-lower+.061))
    g.box(STEEL,(x1,y,(lower+top)/2),(.158,.489,top-lower))
    g.box(STEEL,((x0+x1)*.5,y,lower),(x1-x0+.24,.414,.166))
def fence(g,a,b,h=1.113,span=1.248,mat=STEEL):
    a,b=V(a),V(b);u=(b-a).normalized()
    n=max(1,ceil((a-b).length/span))
    for j in range(n+1):
        x=mix(a,b,j/n)
        g.box(mat,x+Z*h*.5,(.069,.069,h))
        if j==n:break
        for k in range(1,9):
            mid=mix(a,b,(j+k/9)/n)
            g.box(mat,mid+Z*h*.51,(.019,.019,h-.146))
    for up,w in [(h,.052),(.093,.036)]:g.beam(mat,a+Z*up,b+Z*up,w,w*.813)
    g.cylinder(DOOR,a+Z*(h+.054),b+Z*(h+.054),.034,10)
def hip(g,x0,x1,y0,y1,e,h,fall=.478,small=False):
    a=(x1-x0)*.5;b=(y1-y0)*.5
    cx,cy=x0+a,y0+b;w=min(a,b)*.977
    def corners(k,z):return [v(cx+sx*(a-k),cy+sy*(b-k),z) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    g.block(SLATE,x0,x1,y0,y1,e-fall,e)
    l=corners(0.,e);u=corners(w,e+h)
    g.face(ZINC,u)
    for i in range(4):
        j=(i+1)%4
        g.face(ZINC,(l[i],l[j],u[j],u[i]))
        g.beam(STEEL,l[i]-.056*Z,l[j]-.056*Z,.112,.138)
        g.beam(('c0c4c0',.472,.325),l[i]+Z*.059,l[j]+Z*.059,.054,.071)
        g.beam(LIP,l[i],u[i],.139,.163)
        if small:continue
        span=(l[j]-l[i]).length
        for along in np.arange(.223,span,.463):
            top=min(w,along,span-along)
            c=mix(l[i],l[j],along/span)
            dirs=(Y,-X,-Y,X)
            end=c+dirs[i]*top+Z*h*(top/w)
            g.beam(('83888b',.359,.519),c+Z*.017,end+Z*.017,.037,.023)
    if a>b:g.beam(LIP,v(cx-a+w,cy,e+h),v(cx+a-w,cy,e+h),.153,.177)
    else:g.beam(LIP,v(cx,cy-b+w,e+h),v(cx,cy+b-w,e+h),.153,.177)

def south(where):
    d=D;g=Mesh();gold=honed('e7e3d9');dark=honed('777e86')
    # Eight bays centred on the lobby and four more either side of the sunken courts.
    b=d.bay;edge=6.17*b;centre=.747*d.curtain*b
    voids=[(-d.door,d.door,d.step,d.shade_h-d.shade-.441),(-centre,centre,S[4],PAR+.01)]
    for level,z in enumerate(S):
        for i in range(12):
            x=b*(i-5.5);h=d.top if level==4 else d.height
            if abs(x)<1.6*b and level in (1,4):continue
            if level==0 and abs(x)<2.15*b:continue
            voids.append((x-d.width*.5,x+d.width*.5,z,z+h))
            window(g,x,0.,z,d.width,h,level*105+i*63,-1 if i<6 else 1)
    cladding(g,dark,-edge,edge,0,LOW-.173,BELT,voids,1.067,.72)
    cladding(g,gold,-edge,edge,0,BELT,PAR,voids,1.067,.712)
    # Recessed stair windows break the regular grid of classrooms.
    for sg in [-1,1]:
        x=(edge+35.5)*.5*sg;q=2.428
        x0,x1=sorted((edge*sg,35.5*sg))
        narrow=[(x+w*sg-.553,x+w*sg+.553,z,z+2.809)for z in S[:2]for w in (-1.202,1.121)]
        cladding(g,dark,x0,x1,0,LOW-.18,BELT,narrow)
        for a,k,u,t in narrow:glazing(g,(a+k)*.5,.173,u,k-a,t-u,1,[.841])
        lim=S[4]+d.top-.082
        cladding(g,gold,x0,x1,0,BELT,PAR,[(x-q,x+q,BELT,lim)],1.035,.71)
        holes=[]
        for j,z in enumerate([S[2]+.091,S[3]-.596,S[4]-.223]):
            for offset in [-.991,.923]:
                mid=x+offset*sg;h=2.326 if j!=2 else 2.51
                holes.append((mid-.732,mid+.732,z,z+h))
                glazing(g,mid,d.recess+.111,z,1.464,h,1,[.762],wide=.081)
        cladding(g,gold,x-q-.145,x+q+.145,d.recess,BELT,lim+.06,holes,1.015,.701)
        for offset in [-q,q]:g.box(FACE,(x+offset,d.recess*.5+.089,(lim+BELT)*.5),(.153,d.recess+.162,lim-BELT))
        for z in [7.859,8.422,lim]:g.box(LIP,(x,d.recess*.5-.023,z),(q*2.069,d.recess+.287,.133))
    g.done('石材网格 / 十二开间与两侧楼梯',where,edge=.006)
    g=Mesh()
    ribbon(g,-35.498,-centre,.511,PAR,d.eave-.523,7)
    ribbon(g,centre,35.498,.511,PAR,d.eave-.523,7)
    for x in [-35.063,35.063]:g.box(SLATE,(x,.18,(PAR+d.eave)*.5),(.916,.662,d.eave-PAR))
    g.box(STEEL,(0.,.01,PAR-.081),(71.16,.335,.179))
    g.box(STEEL,(0.,-.029,d.eave-.629),(71.141,.498,.267))
    for i in range(5):
        x=(i-2)*centre*.4
        glazing(g,x,.127,S[4],centre*.4,d.eave-S[4]-.719,1,[.914,2.471,4.069])
        glazing(g,x,.104,S[4]+.931,1.596,1.562,2)
    for x in np.linspace(-centre,centre,6):
        g.box(SLATE,(x,-.099,(S[4]+d.eave)*.5),(.176,.431,d.eave-S[4]-.311))
    for j in range(35):
        x=(j-17)*2.045
        g.box(STEEL,(x,-.451,d.eave-.758),(.206,1.526,.263))
    g.done('中央通窗与阁层 / 五格中悬',where,edge=.012)
    portico(where)
def portico(where):
    d=D;g=Mesh();top=d.shade_h;step=d.step
    mat=honed('777e86')
    cladding(g,mat,-d.portico,d.portico,-d.depth,step,top,holes=[(-d.door,d.door,step,top-d.shade-.451)],dx=.889,dz=.653)
    g.block(BASALT,-d.portico,d.portico,-d.depth,-.019,top-d.shade,top)
    g.block(LIP,-d.portico-.159,d.portico+.159,-d.depth-.234,.094,top-.128,top+.071)
    g.block(BASALT,-d.portico+.347,d.portico-.347,-d.depth+.361,-.015,top+.037,top+.129)
    g.block(STEEL,-d.portico+.371,d.portico-.371,-d.depth+.39,.011,top+.113,top+.141)
    for sg in (-1,1):
        g.block(GRAY,d.door*sg,d.portico*sg,-d.depth+.353,.262,step,top-d.shade)
        for i in range(5):
            g.box(SEAM,(sg*d.door,-d.depth*.5,step+(i+1)*.739),(.019,d.depth,.013))
    # Full width glazed pairs recessed behind a covered stone landing.
    ftop=top-.967
    n=9;panew=d.door*2/n
    for i in range(n):
        x=(i-4)*panew
        g.box(DOOR,(x-panew*.5,.192,(ftop+step)*.5),(.089,.195,ftop-step))
        glazing(g,x,.201,step+2.627,panew,ftop-(step+2.627),1,metal=DOOR,clear=True)
        if i==4:continue
        glazing(g,x,.174,step,panew,2.612,2,metal=DOOR,clear=True,wide=.079,bar=.131)
        for s in (-1,1):
            pt=v(x+s*.166,.055,step+1.119)
            g.cylinder(LIP,pt-.366*Z,pt+.366*Z,.022,9)
            g.box(('afb9b7',.447),pt+Y*.083+X*.36*s+Z*.219,(.520,.015,.046))
    for s in (-1,1):
        jamb=Mesh()
        glazing(jamb,s*panew*.5/2.,0.,0.,panew*.5,2.615,1,metal=DOOR,clear=True)
        jamb.cylinder(LIP,v(s*.864,-.102,.689),v(s*.864,-.102,1.475),.019,11)
        g.join(jamb,(-s*panew*.5,.164,step+.021),rotz(1.193*s))
    for y in [-2.423,-1.041]:
        for x in [-6.55,-3.23,0.,3.23,6.55]:
            g.cylinder(STEEL,(x,y,top-d.shade-.091),(x,y,top-d.shade-.032),.142,16)
            g.cylinder(('light','ffe7bd',2.28),(x,y,top-d.shade-.096),(x,y,top-d.shade-.091),.112,16)
    g.box(('29698d',.344,.318),(0,-d.depth-.039,top-.704),(.729,.095,.394))
    o.label('1',CEIL,v(0,-d.depth-.096,top-.705),.309,where,fname='msyh.ttc',extrude=.003)
    g.done('工一 / 南雨篷与入口门厅',where,edge=.012)
    # The entrance plaza and door bridge are one storey above grade at the north.
    g=Mesh()
    w=d.portico-1.47;end=d.platform;depth=end-1.369
    g.block(BASALT,-w,w,-depth,.36,LOW-.142,step-.11)
    for j,(ya,yb) in enumerate(zip(np.linspace(-depth,.222,10),np.linspace(-depth,.222,10)[1:])):
        for k in range(-13,13):
            g.block(('tint',JAMB,1.+((k+j*2)%3-1)*.066),w*k/13+.004,w*(k+1)/13-.004,ya+.003,yb-.003,step-.134,step)
    for i in range(3):
        y=-end+i*.45634
        for k in range(-9,9):
            g.block(('tint',GRAY,.94 if (k+i)%7 else .868),w*k/9+.002,w*(k+1)/9-.002,y,y+.462,-.18,(i+1)*step/3)
            g.box('base_stone',(w*(k+.5)/9,y+.013,(i+1)*step/3-.015),(w/9-.007,.076,.032))
    for sg in (-1,1):
        x=(w+.258)*sg
        g.box(BASALT,(x,-end*.5,step*.5),(.533,end,step+.272))
        g.box(LIP,(x,-end*.5,step+.111),(.567,end,.127))
        fence(g,v(x,-end+.115,step+.162),v(x,-d.depth,step+.162))
    g.done('上三步 / 无障碍连桥',where,edge=.009)
def inside(where):
    d=D;g=Mesh();h0=[LOW,d.step,S[2]-.786,S[3]-.895,S[4]-.849,PAR-.127,d.eave-.522]
    for z in h0:
        regions=[(-35.454,35.454,.288,22.803)] if z in (LOW,h0[-1]) else [(-35.454,35.454,8.721,22.803),(-35.454,35.454,1.348,3.391),(-29.66,29.66,3.391,8.721),(-29.66,29.66,.272,1.348)]
        if z not in (LOW,h0[-1]):
            for sign in (-1,1):
                regions.append((sign*33.775,sign*35.454,3.391,8.721))
        for x1,x2,y1,y2 in regions:
            g.block(WALL,x1,x2,y1,y2,z-.243,z-.034)
            g.block(('a0998a',.309,.114),x1,x2,y1,y2,z-.034,z)
    for i,(lo,hi) in enumerate(zip(h0,h0[1:])):
        for sg in (-1,1):
            x=sg*26.69
            g.box(CEIL,(x,8.641,(lo+hi)*.5),(16.086,.247,hi-lo))
            g.box(CEIL,(sg*18.751,4.52,(lo+hi)*.5),(.238,8.412,hi-lo))
            for x in (12.775,21.682,30.651):
                g.box(WALL,(sg*x,11.905,(lo+hi)*.5),(.661,.672,hi-lo))
            if i==1:continue
            for x in ((0.,9.176) if sg<0 else (9.176,)):
                g.box(WALL,(sg*x,4.42,(lo+hi)*.5),(.191,8.483,hi-lo))
            g.box(WALL,(sg*9.68,8.639,(lo+hi)*.5),(19.487,.213,hi-lo))
        g.box(CEIL,(0,13.524,(lo+hi)*.5),(27.628,.215,hi-lo))
    for x in [-9.061,-4.52,4.52,9.061]:
        g.box(WALL,(x,6.011,d.step+1.869),(.668,.668,3.839))
    for xx in (-7.048,-3.532,3.532,7.048):
        for yy in (2.332,5.176,8.844,11.65):
            g.box(('light','e3ebe9',1.32),(xx,yy,h0[2]-.399),(1.483,.129,.061))
        g.box(('5d655a',.457),(xx,13.354,d.step+1.76),(2.941,.049,1.474))
    # Two straight landings and repeated paired flights behind the stair glazing.
    for sg in [-1,1]:
        x=sg*31.724
        for i,(lo,hi) in enumerate(zip(h0,h0[1:])):
            rise=(hi-lo)/26
            for end in [0,1]:
                u=x+(2*end-1)*.938
                for j in range(13):
                    y=3.591+(j if not end else 12-j)*.304
                    top=lo+rise*(j+1+13*end)
                    g.box(GRAY,(u,y,top-.104),(1.737,.319,.208))
                direction=1.-2*end
                pa=v(x-direction*.13,3.598 if not end else 7.223,lo+end*rise*13)
                pb=pa+v(0,12*.304*direction,13*rise)
                fence(g,pa,pb,.986,.844)
            g.box(GRAY,(x,8.03,lo+13*rise-.088),(4.641,1.45,.176))
    g.done('回廊 / 交通核与下沉层',where)

def panelled(g,origin,turn,span,bays,levels=5,back=False,detail=True):
    part=Mesh()
    lo=S[:levels];holes=[];bay=span/bays
    for i,sill in enumerate(lo):
        for j in range(bays):
            x=span*.5+bay*(j-(bays-1)*.5)
            w=min(bay*.619,D.width);h=D.top if i==4 else D.height
            if back and (i in (1,2) and abs(x-span*.5)<7.52):continue
            holes.append((x-w*.5,x+w*.5,sill,sill+h))
            window(part,x,0,sill,w,h,1535*i+3487*j+771,1 if x>span*.5 else -1,detail=detail)
    if back:
        holes.append((span*.5-8.41,span*.5+8.41,D.step,S[2]+D.height+.27))
        for i in range(9):
            x=span*.5+(i-4)*16.82/9
            if i!=4:glazing(part,x,.16,D.step,16.82/9,3.64,2,[2.514],clear=True)
            glazing(part,x,.16,D.step+3.64,16.82/9,4.02,2,[2.42],clear=True)
    top=PAR-(5-levels)*4.17
    if detail:
        cladding(part,honed('777e86'),0,span,.0,LOW-.14,BELT,holes,.957,.731)
        cladding(part,honed('e7e3d9'),0,span,.0,BELT,top,holes)
    else:
        o.panel(part,BASALT,0.,span,.0,LOW-.135,BELT,holes,.267)
        o.panel(part,FACE,0.,span,.0,BELT,top,holes,.257)
    ribbon(part,0,span,.346,top,D.eave-.526-(5-levels)*4.17,bays+1,detail=detail)
    g.join(part,origin,rotz(turn))
def wings(where):
    d=D;g=Mesh()
    panelled(g,(35.5,22.911,0),pi,71.,15,back=True,detail=False)
    for k in (-1,1):
        panelled(g,(35.5*k,.0 if k>0 else 22.911,0),pi/2*k,22.911,5,detail=False)
    hip(g,-35.5-d.top_inset,35.5+d.top_inset,-d.soffit,23.88,d.eave,2.086,.556)
    # Two short return ridges on the eastern and western sides of the light court.
    for sg in (-1,1):
        cx,dx=(55.354,15.352) if sg>0 else (-56.309,15.159)
        x0=cx-dx;x1=cx+dx;y0=-.242;y1=22.71
        panelled(g,(x0,y0,0),.0,x1-x0,6,detail=True)
        panelled(g,(x1,y1,0),pi,x1-x0,6,detail=False)
        panelled(g,(x0,y1,0),-pi/2,y1-y0,5,detail=False)
        panelled(g,(x1,y0,0),pi/2,y1-y0,5,detail=False)
        for z in [LOW,d.step,S[2]-.736,S[3]-.828,S[4]-.887,PAR-.172,d.eave-.62]:
            g.block(WALL,x0+.211,x1-.236,y0+.22,y1-.219,z-.218,z)
        g.box(WALL,(cx,10.93,7.935),(27.52,.226,23.48))
        for r in [-8.,0.,8.]:g.box(WALL,(cx+r,5.725,7.935),(.237,10.514,23.48))
        hip(g,x0-1.18,x1+1.18,y0-1.118,y1+1.036,d.eave-.191,2.041)
        u0,u1=sorted([35.392*sg,cx-sg*dx+.042*sg])
        for y in [3.225,18.47]:
            for j in range(5):
                z=[LOW,d.step,S[2]-.736,S[3]-.828,S[4]-.887,PAR-.172][j]
                glazing(g,(u0+u1)*.5,y,z+.181,(u1-u0),3.853,4,[1.264,3.181],clear=True)
                g.box(SLATE,((u1+u0)*.5,y,z),(u1-u0,.256,.478))
        for z in [LOW,d.step,S[2]-.736,S[3]-.828,S[4]-.887,PAR-.172]:
            g.block(SLATE,u0,u1,3.112,18.656,z-.231,z)
        l,r=sorted((15.121*sg,35.42*sg))
        for x,y,t in [(r,22.94,pi/2),(l,39.495,-pi/2)]:
            panelled(g,(x,y,0.),t,16.555,4,detail=False)
        hip(g,l-.88,r+.88,18.391,40.347,d.eave-.119,1.826)
        g.block(WALL,l+.329,r-.334,22.75,39.484,d.eave-1.5,d.eave-.562)
    g.done('双翼 / 过街廊与坡屋面',where)
def lake_side(where):
    # The north cloisters are visible from the lake and the campus flyover.
    g=Mesh();d=D
    def volume(a,b,l,r,count=4):
        for x,y,angle,span in [(b,r,pi,b-a),(a,l,0.,b-a),(a,r,-pi/2,r-l),(b,l,pi/2,r-l)]:
            panelled(g,(x,y,0.),angle,span,max(3,round(span/4.39)),count,detail=False)
        z=PAR-(5-count)*4.17
        g.block(LIP,a-.14,b+.14,l-.12,r+.12,z-.257,z+.052)
        g.block(('659358',.714),a+.818,b-.818,l+.781,r-.781,z+.02,z+.136)
    for sg in [-1,1]:
        a,b=sorted((sg*15.17,sg*30.86))
        volume(a,b,39.48,65.42,4)
        a,b=sorted((sg*22.04,sg*39.526))
        volume(a,b,65.4,99.106,4)
        a,b=sorted((sg*21.88,sg*33.987))
        for i in range(3):
            bot=LOW+i*4.082
            g.box(WALL,((a+b)/2,101.493,bot),(b-a,5.584,.307))
            for x in [a,b]:g.box(STEEL,(x,101.45,bot+1.87),(.179,5.176,4.07))
        a,b=sorted((sg*15.03-.48,sg*41.257-.48))
        volume(a,b,103.52,124.916,3)
        hip(g,a-1.26,b+1.26,102.77,126.197,d.eave-8.342,1.759)
        xc=(a+b)*.5-4.039*sg
        glazing(g,xc,126.856,LOW+.791,12.796,8.027,10,[3.703,7.11])
        o.framed(g,FACE,(xc,126.967,LOW+4.836),(13.93,9.352),.658,.721)
        for x in np.linspace(xc-6.381,xc+6.381,11):g.box(STEEL,(x,127.132,LOW+4.846),(.123,.476,8.113))
    # Raised lecture hall, three central supports leave the courtyard passable.
    bottom=LOW+8.18
    for x in [-10.365,.0,10.365]:g.box(FACE,(x,83.528,LOW+4.091),(1.15,1.88,8.192))
    for z in [bottom,bottom+4.244,bottom+8.561]:
        g.block(WALL,-22.31,22.31,64.392,84.949,z-.431,z)
    glazing(g,0.,84.982,bottom,40.37,8.129,32,[1.41,4.037,6.92])
    o.framed(g,FACE,(0,85.014,bottom+4.179),(44.762,9.358),1.242,.874)
    for x in np.linspace(-19.7,19.7,39):g.box(STEEL,(x,85.274,bottom+4.106),(.097,.473,7.837))
    glazing(g,0.,64.138,bottom,44.589,8.478,33,[3.917,6.952])
    for x in [-22.25,22.25]:g.box(FACE,(x,74.375,bottom+4.187),(.47,20.444,8.591))
    for yy in [65.8,83.903]:ribbon(g,-31.42,31.42,yy,bottom+8.68,bottom+11.031,21)
    hip(g,-32.18,32.18,64.266,85.103,bottom+11.355,1.851)
    import school_mark
    for z in (4.85,5.95):
        g.box(STEEL,(0,85.546,bottom+z),(8.698,.086,.057))
        for x in (-4.,0.,4.):g.box(STEEL,(x,85.336,bottom+z),(.065,.346,.061))
    pts=[v(x,85.58,bottom+5.392+dz) for x,dz in zip((3.352,1.035,-1.206,-3.348),(.081,.008,.139,-.071))]
    school_mark.sign(where,'工一 / 临湖面毛体校名',pts,(1.98,1.907,1.027,1.848),('922629',.407),rot=pi,depth=.17)
    g.done('北庭 / 跨院教室与临湖两厅',where)
@lru_cache(None)
def building():
    where=asset('工一 / 三横一纵')
    south(where);inside(where);wings(where);lake_side(where)
    return where

@lru_cache(None)
def opposite():
    """North elevation of the water resources building (w153752721).
    Main mass stepped into the rise. The facing wings frame the garden.
    """
    w=asset('工八 / 北门前庭')
    g=Mesh();base=3.66;h=3.811
    wall=('bcb8af',.649);stucco=('c6c6bd',.643);sash=('535651',.519,.241)
    skylight=('404848',.329,.461)
    def section(x0,x1,y0,y1,sg=False):
        e=base+4*h+.102
        for x,y,length,angle in [(x1,y1,x1-x0,pi),(x0,y1,y1-y0,-pi/2),(x0,y0,x1-x0,0.),(x1,y0,y1-y0,pi/2)]:
            fa=Mesh();n=5 if angle==pi and sg else round(length/3.752)
            cl=length/n
            holes=[]
            for i in range(n):
                loc=(i+.5)*cl
                for j in range(4):
                    z=base+h*j+.808;u=loc-.947;v0=loc+.947
                    if not sg and angle==pi and abs(loc-length/2)<3.61 and j==0:continue
                    holes.append((u,v0,z,z+2.13))
                    glazing(fa,loc,.177,z,1.894,2.125,2,[1.623],metal=sash)
                    fa.box(NIGHT,(loc,.845,z+1.083),(2.62,.072,3.28))
                    fa.box(stucco,(loc,-.017,z),(2.156,.294,.077))
                    if (j+i*3)%5==0 and j<3:
                        fa.box(WALL,(loc+.114,-.234,z-.422),(.874,.457,.589))
                        fa.cylinder(GRAY,(loc+.22,-.454,z-.416),(loc+.22,-.473,z-.416),.232,12)
            if angle==pi and not sg:
                holes.append((length/2-3.376,length/2+3.376,base,base+h-.318))
                glazing(fa,length/2,.311,base,6.752,h-.311,7,[2.59],metal=DOOR)
                fa.box(wall,(length/2,-1.521,base+h),(8.612,3.363,.393))
                for s in [-1,1]:
                    fa.box(stucco,(length/2+3.714*s,-2.881,base+h/2),(.651,.617,h))
            o.panel(fa,wall,.0,length,0.,base-.761,e,holes,.311)
            for alt,rw in [(base+.141,.369),(base+2*h,.142),(e-.137,.345)]:fa.box(stucco,(length*.5,-.052,alt),(length+.038,.148,rw))
            g.join(fa,(x,y,0),rotz(angle))
        for k in range(5):g.block(WALL,x0,x1,y0,y1,base+k*h-.264,base+k*h)
        # Grey tiled hipped roofs, designed for long shots and reflections.
        plate=Mesh()
        hip(plate,x0-.691,x1+.691,y0-.781,y1+.761,e+.431,3.19,.325)
        plate.materials=[('545454',.629)if m==ZINC else ('605f59',.598) if m==SLATE else m for m in plate.materials]
        g.join(plate)
    section(-41.163,-20.814,-111.93,-57.02,True)
    section(22.543,42.279,-112.42,-57.622,True)
    section(-20.814,22.543,-92.17,-72.044)
    g.done('工八 / 石灰墙与灰瓦',w)
    return w
