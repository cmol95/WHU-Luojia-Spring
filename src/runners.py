"""Athletes on lane centrelines. Independent motions for each actual foot.
All armatures and clothes retain the same geometry and key frequency as close shots."""
from hallstone import *
import runway as field
import actors,students,unit
from dataclasses import replace
xs=field.xyz
def kit(i):
    source,name,jacket,pants,uniform,shoe=[(15,'阿清','e4e8dd','243044','male_casualsuit06','shoes05'),
        (10,'小露','c45841','213e4e','female_casualsuit01','shoes05'),
        (3,'江帆','29697c','292c40','male_casualsuit02','shoes06'),
        (12,'阿北','f1d6b4','78423c','female_casualsuit01','shoes06'),
        (1,'一林','c46041','344454','male_casualsuit04','shoes05'),
        (4,'泽','32589e','c4b598','male_casualsuit06','shoes06'),
        (14,'小文','dfdcc9','34475b','male_casualsuit02','shoes05')][i]
    return replace(actors.member(source),name=name,jacket=jacket,bottom=pants,uniform=uniform,shoe=shoe,style=1.,sports=i+1,pack='',glasses=False,width=1.039)
def lane(n):return field.R0+(n-.5)*field.LANE
def joints_in_curve(rad,speed):
    # In the rig's frame the track turns towards +X. Transform each ankle
    # on its own arc. A single rotating root would slide the outside shoe.
    center=v(rad,0,0);lean=atan2(speed*speed,9.81*rad)
    def hook(f,t,phase,sl):
        original=sl.copy()
        def warp(a):
            u=rotz(-a.y/rad)
            # The arc parameter already consumes longitudinal displacement.
            # Preserve the transverse offset and height, then turn once.
            return center+u@v(a.x-rad,0,a.z),u
        hip=sl['pelvis'][0]
        mid,turn=warp(hip)
        roll=Q(Y,lean)
        body=turn@roll
        off=mid+turn@(roll@(Z*hip.z)-Z*hip.z)
        for name,(a,r) in original.items():
            sl[name]=off+body@(a-hip),body@r
        # A lean moves the pelvis over the inside foot. Lower the hips if
        # required by the stance leg; never retract the foot from the floor.
        settle=0.
        for side in ['.L','.R']:
            A,B,C=[original[k+side][0]for k in ('thigh','shin','foot')]
            goal,foot=warp(C)
            hip=sl['thigh'+side][0]
            reach=(B-A).length+(C-B).length-.0004
            zmax=goal.z+sqrt(max(.00001,reach**2-(hip.xy-goal.xy).length_squared))
            settle=max(settle,hip.z-zmax)
        if settle>0:
            for name,(a,r)in sl.items():sl[name]=a-Z*settle,r
        for side in ['.L','.R']:
            keys=[k+side for k in ['thigh','shin','foot']]
            A,B,C=[original[n][0] for n in keys]
            j1=sl[keys[0]][0]
            goal,foot=warp(C)
            line=(C-A).normalized()
            pole=body@((B-A)-line*(B-A).dot(line))
            j2,j3=actors.ik(A,B,C,j1,goal,pole.normalized())
            r1=(B-A).rotation_difference(j2-j1)@original[keys[0]][1]
            r2=(C-B).rotation_difference(j3-j2)@original[keys[1]][1]
            sl.update({keys[0]:(j1,r1),keys[1]:(j2,r2),keys[2]:(j3,foot@original[keys[2]][1])})
    return hook
def bend(where,who,num,period,stride,phase,station):
    r=lane(num);s=pi*r*1.5+2*field.L
    a=s+station-(phase-.51)*stride
    p,t,n=field.course(a,r-field.R0,-.00019)
    yaw=atan2(t.x,-t.y)
    pl=students.person(where,kit(who),p,yaw,'run',pack=False,period=period,phase=phase,stride=stride,
        sub=joints_in_curve(r,stride*24/period))
    pl.ob['lane']=num;pl.ob['station']=a;pl.ob['arc_radius']=r
    return pl
def straight(where,c,who,num,x,period,stride,phase,look=0.):
    y=lane(num)
    end=x-stride*(c.frames-1)/period
    assert end>-field.L and x<field.L,(x,end)
    p=students.passing(where,kit(who),xs(x,y,-.00016),xs(end,y,-.00016),'run',period=period,phase=phase,stride=stride,pack=False,look=look,continuity=who+(596 if who==0 else 590))
    p.ob['lane']=num
    return p
def far(c):
    where=layer('演员 / 操场里的日常')
    # Small, widely separated groups. No looping crowds.
    bend(where,6,1,7.887,1.278,.731,-4.227)
    bend(where,4,2,8.16,1.071,.384,-6.713)
    bend(where,5,3,8.641,1.151,.663,-22.14)
    bend(where,3,1,8.476,.994,.851,21.175)
    def cross(i,x,y,u,w,z,period,phase,gesture='',pack=False):
        return students.passing(where,i,point(x,y,z),point(u,w,z),gesture=gesture,period=period,phase=phase,pack=pack)
    cross(2,5.39,-20.002,.624,-19.637,D+.0005,12.834,.218,'book',True)
    cross(7,-19.047,-21.051,-14.632,-20.671,D+.0005,13.401,.746,'',True)
    cross(14,13.524,-30.138,17.138,-30.518,steps_z(),14.012,.34)
    cross(11,-7.905,-10.157,-3.09,-10.103,D+.010,12.385,.406,'',True)
    cross(9,-15.982,-10.316,-12.178,-10.262,D-.001,14.196,.618,'',True)
    for i,x,y,a,gesture in [(0,-17.52,-36.216,1.628,'phone'),(3,-16.751,-36.562,-2.034,''),(8,16.217,-35.773,-1.904,'')]:
        students.person(where,i,point(x,y,-.00685),AZ+a,'stand',gesture,pack=False,phase=.173*i+.321,look=(.081,.128))
def steps_z():return P.under-.0005
def sprint(c):
    where=layer('演员 / 第一道的脚步')
    straight(where,c,1,1,17.419,8.159,1.071,.749)
    straight(where,c,0,2,18.437,7.887,1.278,.472)
    straight(where,c,2,5,22.161,8.312,1.157,.047)
    # Track almost, but not quite, at the sprinter's velocity.
    def path(f,t):
        x=17.419-71*t*1.071/8.159
        p=xs(x+1.8-.912*t,34.488-.217*t,.172+.091*t+.004*sin(t*tau))
        target=xs(x-.323+.635*t,37.125,.281+t*.035)
        return p,target,(xs(x,37.11,.311)-p).length,48.651
    bpy.context.scene.render.motion_blur_shutter=.309
    unit.roll(c.slug,48.651,2.48,path,rate=2)
