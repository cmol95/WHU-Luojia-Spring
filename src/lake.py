"""From the first ripple to the last light on the swimming platform."""
from geo import *
from unit import track,locked,roll
from dock import world as w
import dock,windlake,students,actors,cine,mats,geoscene as site,air
def district(n):
    a=layer('山水 / 武昌与东湖')
    def valid(x,y,dist=0):
        u,t=dock.uv(x,y)
        if dist<119:return True
        if n==3:return u>0 and t>-.22*u
        if n==43:return u<0 and t>1.16*u-30
        if n==44:return t>25 or u<0
        if n==4:return True
        return t<87 or t<abs(u)*.21
    onshore=n in (4,52)
    import waterfront
    site.ground(a,center=tuple(dock.P[:2]),span=6250,res=3.5 if onshore else 6,detail=458,adjust=waterfront.terrain)
    import lakeside_halls
    add=(4,43,52)
    if n in add:lakeside_halls.build(a,n)
    site.buildings(a,dock.P[:2],4910.,skip=(('w1477028022',)+lakeside_halls.KEYS if n in add else ()),accept=valid,detail=274,dress=n in add)
    if n!=44:
        site.population(a,dock.P[:2],2240.,valid,cut=waterfront.cut,lod4=253,lod3=74,density=.87,wind=False)
        site.outerwood(a,sector=valid,span=5100)
    if onshore or n==43:
        waterfront.build(a,n)
    return a
def sitting(where,n):
    keepsakes(where)
    # From right at golden hour. Recall the two at the stair, now with a classmate.
    for i,(x,actor,yaw,start,slip) in enumerate([(-1.043,2,-.18,-2,.282),(-.082,1,-.013,-18,.26),(1.137,0,.215,-32,.218)]):
        continuation=84 if n==44 else 0
        def look(f,k=i):
            f+=continuation
            t=(f-start)/24
            delta=.133*sin(t*.86+k*1.5)
            if n==52:
                if k==0:return -.384+.116*sin(t*.945),.117+.022*sin(t*1.566)
                if k==1:return -.057+.086*cos(.931*t)+.311*bell((f-139.)/51.),.23-.29*smooth((f-10.)/34.)+.017*sin(1.217*t)
                return .123+.193*bell((f-51.)/33.)-.122*sin(t*.94),.342+.075*cos(t*.87)
            if k==0:return -.25+delta+.18*smooth((f-95.)/50),.154+.071*sin(t*2)
            if k==1:return .376*bell((f-138.)/37)+delta,.041+.102*bell((f-126.)/59.)
            return -.05+.281*bell((f-44.)/39)+delta,.16+.117*sin(t)
        from dataclasses import replace
        star=replace(actors.CAST[actor],fingers=True,spring_canvas=(i==0),style=(-.7 if i==0 else actors.CAST[actor].style))
        inc=(-.0067,.0024,-.0009)[i]
        shift=(.041,0.,0.)[i]
        a=students.person(where,star,w(x,dock.END-slip+shift,dock.K-.458+inc),dock.A+pi+yaw,
            'pier',lod=1,pack=False,look=look,chair=.452,start=start,rate=2,phase=continuation/13.3,custom=lambda f:{'shore':i,'seconds':(f-start+continuation)/24.,'shore_scene':n,'shore_frame':f})
        a.ob['SPOT']=i+1
        settle(a,.458-inc,slip-shift,yaw)
def others(where,n):
    if n==3:
        # A lone student at the old swimming platform establishes the scale before dawn.
        # No footfalls on this beat. The morning counterpart to the three at sunset.
        from dataclasses import replace
        first=replace(actors.CAST[2],style=-.7,spring_canvas=True,fingers=True)
        students.person(where,first,w(.652,33.268,dock.K),dock.A+pi*.583,'stand','camera',pack=False,lod=0,
                        look=lambda f:(-.061+.083*smooth((f-12.)/69.),.045+.026*bell(f-22.,24.)))
    if n in (43,52,4):
        for i,(num,x,y,dtheta,motion) in enumerate([(12,-28.825,26.51,-.2,'camera'),(6,31.84,26.491,.13,''),(4,35.21,26.349,.53,'phone'),(15,46.61,26.58,1.4,'')]):
            students.person(where,num,w(x,y,dock.D),dock.A+pi+dtheta,'stand',motion,lod=2,look=lambda f:.34*sin(f/32))
        for i,(actor,x,y,yaw,gesture) in enumerate([(5,-46,26.16,.002,''),(3,-45.21,26.15,-.04,''),(13,.8,-3.51,pi/2,'phone'),(9,-.227,12,-pi/2,''),(14,24,.351,-pi,'')]):
            v0=(.975+i*.047)/24*(bpy.context.scene.frame_end-1)
            students.passing(where,actor,w(x,y,dock.D),w(x+v0*cos(yaw),y+v0*sin(yaw),dock.D),lod=2,phase=.16*i,period=15-i*.31,gesture=gesture)
def take(c):
    n=c.number
    if n==1:
        from opening import petal
        return petal(c)
    dawn=n in (3,4);spec={3:'dawn',4:'dawn',43:'sunset',44:'sunset',52:'last'}[n]
    solar=cine.sky(spec,az=-15.5 if n==3 else -13 if dawn else 166.,alt=3.31 if dawn else 4.6 if n!=52 else 1.96,
        sun=.538 if dawn else 1.58 if n!=52 else 1.18,fill=1.24,ex=(.264 if n==3 else .92) if dawn else -.156 if n==43 else .008 if n==44 else .741)
    if n==3:
        bpy.context.scene['东湖近晨']=True
        solar.data.angle=radians(.589)
        solar.data.color=shade('ffd4aa')
        solar.data.energy=.248
        # A broken reflection through low cloud. Keep diffuse spill on the pier.
        sky=solar.copy();sky.data=solar.data.copy()
        sky.name='东湖 / 云隙透光'
        bpy.context.scene.collection.objects.link(sky)
        solar.visible_glossy=False
        sky.visible_diffuse=False
        sky.visible_volume_scatter=False
        sky.visible_transmission=False
        sky.data.energy=.0067
        sky.data.angle=radians(.639)
    air.mist(8,1139 if n==3 else 991 if dawn else 1231,.535 if dawn else .347,(.396,.547,.684) if dawn else (.686,.388,.268),.155)
    k=layer('凌波门 / 栈桥');dock.build(k)
    wa=layer('东湖 / 水面')
    origin={3:(-11,24),4:(-43,-15),43:(15,22),44:(0,36),52:(0,45)}[n]
    windlake.basin(wa,origin,{3:.034,4:.113,43:.054,44:.026,52:.086}[n],.73 if dawn else .91)
    district(n)
    cast=layer('演员 / 坐在湖边')
    if n in (44,43,52):sitting(cast,n)
    others(cast,n)
    if n==52:
        cine.light('晚霞 / 湖面反光','AREA',w(-6.3,40.391,5.243),'ffe2cc',363.,(6.14,3.74),w(0,35.45,2.)).visible_glossy=False
        cine.light('西边 / 云层余晖','AREA',w(-6.73,30.32,4.521),'ffbd86',846.,(3.89,2.913),w(0,35.45,2.)).visible_glossy=False
    if n==3:
        track(c,w(-21.1,20.31,.39),w(-19.92,20.721,3.374),w(-4.134,25.866,.913),w(-3.817,26.886,1.334),44.68,5.8,(12.74,15.43))
    elif n==4:
        cine.light('初晴 / 散光','AREA',w(-59.11,-48.2,7.8),'ffeccc',2050.,(6.6,5.18),w(-69.69,-55.964,5.96)).visible_glossy=False
        cine.light('晨曦 / 凌波路低反照','AREA',w(-68.81,-59.515,5.63),'c7e4ff',188.6,(1.641,1.48),w(-68.86,-61.792,3.247)).visible_glossy=False
        cine.light('晨曦 / 校内树冠透光','AREA',w(-66.806,-68.637,10.174),'ffe4b6',1821.5,(3.15,3.16),w(-69.521,-62.42,3.271)).visible_glossy=False
        track(c,w(-72.457,-42.611,4.444),w(-71.581,-42.838,4.434),w(-69.232,-56.073,5.488),w(-69.397,-55.962,5.448),30.114,4.741)
    elif n==43:
        track(c,w(25.871,47.176,2.573),w(24.08,47.747,2.525),w(-1.164,36.536,2.954),w(-1.252,36.739,2.822),48.734,5.2)
    elif n==44:
        track(c,w(3.492,37.62,1.754),w(3.353,37.89,1.834),w(.368,35.865,1.043),w(.206,35.879,1.008),46,4.57,(2.948,3.416))
    elif n==52:
        def path(f,t):
            # Complete the reveal earlier. Preserve the starting composition,
            # the full arc length and the last position for the fade.
            t=clamp(t)
            t=t+.0738*16*t*t*(1.-t)*(1.-t)*(1.+2.19*(t-.5))
            h=.124*t+.876*smooth(t)**1.572
            k=max(0.,h)**1.51
            x=-10.15-25.847*h;y=41.321+91.41*h;z=2.243+51.17*k
            lens=mix(56.431,19.63,.75*smooth(t)+.25*h)
            p=w(x,y,z)
            dist=math.hypot(x-.22,y-35.48)
            turn=atan2(.22-x,y-35.48)-.0411-.008*h
            pitch=atan2(1.946-z,dist)+math.atan((15.072/lens)*(.004+.352*smooth(t)))
            target=w(x+sin(turn)*dist,y-cos(turn)*dist,z+math.tan(pitch)*dist)
            return p,target,math.hypot(dist,z-1.937)+7.*h,lens
        roll(c.slug,56.431,4.19,path,rate=2)
def keepsakes(where):
    import kit
    r=random.Random(385)
    g=Mesh();m=kit.textile('446865');seam='#232a25'
    kit.softcase(g,m,v(0,0,.196),(.149,.094,.201),r)
    kit.softcase(g,kit.textile('344e53'),v(0,.088,.116),(.134,.048,.079),r)
    for i in (-1,1):
        h=[v(.086*i,-.04,.371),v(.113*i,-.112,.308),v(.134*i,-.176,.136),v(.142*i,-.143,.035),v(.147*i,.019,.053)]
        kit.strap(g,m,curve(h,5),.032,.009)
        path=curve([v(-.145,.034,.165),v(-.14,.045,.341),v(-.08,.042,.385),v(0,.048,.39),v(.101,.047,.384),v(.141,.03,.322),v(.145,.022,.23)],6)
        g.tube(seam,[p+Y*(i*.009) for p in path],.0036,6)
        g.box('brass',v(.136,.045,.314+i*.026),(.011,.014,.047))
    kit.strap(g,seam,curve([v(-.061,0,.388),v(-.042,.003,.431),v(.026,.006,.44),v(.062,0,.39)],6),.018,.006)
    g.box('#c59972',v(-.069,.131,.137),(.056,.006,.032))
    g.done('湖边 / 放下的书包',where,w(-1.578,dock.END-.474,dock.K+.00541),dock.A-.278)
    g=Mesh()
    g.lathe(('d7c7ad',.361,.217),v(),[(.031,0),(.034,.008),(.034,.157),(.032,.163),(.03,.165)],21)
    g.lathe('steel',v(),[(.03,.165),(.031,.165),(.031,.171),(.029,.171)],21)
    g.lathe(('#8a3b28',.321,.093),v(),[(.032,.171),(.033,.174),(.033,.208),(.032,.211),(.029,.212)],24)
    g.done('湖边 / 随身杯',where,w(1.526,dock.END-.286,dock.K),dock.A)
    put(students.bookmesh('803f32',layers=2),'湖边 / 旧书',where,w(.512,dock.END-.341,dock.K+.023),rotz(dock.A+.425)@Q(X,-pi/2))
def settle(player,seat,back=None,yaw=0.):
    """Soft fabric contact after skeletal animation. Signed height is actor-local.
    The shins are outside the half-space and continue to swing freely."""
    shirt=next(o for o in player.ob.children if 'casual' in o.name)
    g=bpy.data.node_groups.new('坐下 / 衣料压缩 · '+player.spec.name,'GeometryNodeTree')
    g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def wire(a,b):
        if isinstance(a,(float,int)):b.default_value=a
        else:g.links.new(a,b)
    def node(typ,x,y):
        n=g.nodes.new(typ);n.location=(x,y);return n
    def fn(op,a,b,x,y):
        m=node('ShaderNodeMath',x,y);m.operation=op
        wire(a,m.inputs[0]);wire(b,m.inputs[1]);return m.outputs[0]
    start=node('NodeGroupInput',0,300)
    end=node('NodeGroupOutput',1368,338)
    q=node('GeometryNodeInputPosition',-981,32)
    fields=node('ShaderNodeSeparateXYZ',-786,32);wire(q.outputs[0],fields.inputs[0])
    # Polynomial approximation to a soft contact over the final four millimetres.
    height=fn('SUBTRACT',seat+.00011,fields.outputs[2],-588,72)
    lift=fn('MAXIMUM',height,0.,-327,137)
    t=fn('ABSOLUTE',height,0.,-361,-83)
    x=fn('SUBTRACT',1.,fn('MULTIPLY',t,250.,-171,-80),12,-83)
    x=fn('MAXIMUM',x,0.,175,-154)
    add=fn('MULTIPLY',fn('MULTIPLY',x,x,360,-110),.001,530,-49)
    amount=fn('ADD',lift,add,724,104)
    if back is None:
        valid=fn('GREATER_THAN',fields.outputs[1],-.176,-330,-370)
    else:
        # In pier axes, D > 0 lies behind the front edge. Do not use actor Y
        # directly here: each sitter turns by a different angle towards the water.
        D=fn('ADD',back-.0014,fn('ADD',fn('MULTIPLY',sin(yaw),fields.outputs[0],-591,-334),
             fn('MULTIPLY',cos(yaw),fields.outputs[1],-591,-499),-373,-401),-191,-305)
        def ease(value,start,finish,x,y):
            ramp=node('ShaderNodeMapRange',x,y);ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
            for j,p in enumerate([value,start,finish,0.,1.]):wire(p,ramp.inputs[j])
            return ramp.outputs[0]
        d0,d1=(.042,.018) if yaw<-.1 else (.032,.006)
        rounding=ease(D,-d0,-d1,86,-281)
        high=ease(height,.08211,.05011,100,-543)
        rear=fn('GREATER_THAN',fields.outputs[1],-.176,-191,-582)
        k=fn('MAXIMUM',rear,fn('MULTIPLY',rounding,high,323,-353),519,-310)
        valid=fn('GREATER_THAN',k,0.,728,-353)
        amount=fn('MULTIPLY',amount,k,738,-185)
    vector=node('ShaderNodeCombineXYZ',928,98);wire(amount,vector.inputs[2])
    op=node('GeometryNodeSetPosition',1144,319)
    wire(start.outputs[0],op.inputs['Geometry']);wire(valid,op.inputs['Selection'])
    wire(vector.outputs[0],op.inputs['Offset']);wire(op.outputs[0],end.inputs[0])
    mod=shirt.modifiers.new('衣料 / 台边接触','NODES');mod.node_group=g
