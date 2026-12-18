"""CMU C3D marker curves + sole-aware IK for the campus cast.
No game-time switches. All performers are solved in local metres for every frame.
Mark spacing and durations remain editorial decisions. A phase is one opposite-foot step.
"""
from geo import *
from functools import lru_cache
import bisect,hashlib
@lru_cache(None)
def clips():
    with np.load(DATA/'gait.npz',allow_pickle=False) as z:
        return z['names'].tolist(),{key:z[key].astype(float) for key in z if key!='names'}
def herm(nodes,x):
    """Monotone piecewise cubic through the supplied knots."""
    if x<=nodes[0][0]:return nodes[0][1]
    if x>=nodes[-1][0]:return nodes[-1][1]
    k=bisect.bisect_right(nodes,(x,1e6))-1
    a,b=nodes[k];c,d=nodes[k+1];t=(x-a)/(c-a)
    def slope(i):
        if i==0 or i==len(nodes)-1:return 0.
        p,q=nodes[i-1];r,s=nodes[i];u,w=nodes[i+1]
        j=(s-q)/(r-p);f=(w-s)/(u-r)
        return 2*j*f/(j+f) if j*f>0 else 0.
    return b+(d-b)*t*t*(3-2*t)+(t*(1.-t)**2*slope(k)-t*t*(1-t)*slope(k+1))*(c-a)
# Ankle centre minus the arc traversed while rolling across the support patch.
# C3D captures the human foot. A rigid trainer with a thick rubber toe has a different support curve.
WALK=[(1.176,0.),(1.238,.004),(1.31,.032),(1.41,.122),(1.5,.252),(1.6,.422),(1.70,.621),(1.8,.815),(1.889,.949),(1.958,.993),(2,1.)]
# Finish rolling on the rubber toe before the shoe translates. Brake in
# the air before landing, including the last 6 mm of the heel approach.
SOAR=[(.638,0.),(.697,.008),(.8,.051),(1.,.148),(1.23,.343),(1.46,.563),(1.68,.813),(1.811,.935),(1.901,.989),(1.962,1.)]
CLIMB=[(1.26,0.),(1.349,.006),(1.44,.084),(1.532,.257),(1.635,.518),(1.74,.805),(1.84,.949),(1.934,.995),(2.,1.)]
DESC=[(1.19,0.),(1.272,.027),(1.4,.161),(1.56,.511),(1.69,.879),(1.792,.989),(1.879,1.),(2.,1.)]
WH=[(1.148,0.),(1.214,.008),(1.34,.032),(1.473,.049),(1.64,.026),(1.737,.022),(1.8,.021),(1.89,.021),(1.952,.012),(2.,0.)]
RH=[(.609,0.),(.716,.034),(.869,.082),(1.015,.123),(1.166,.123),(1.4,.072),(1.60,.052),(1.72,.054),(1.817,.043),(1.911,.022),(1.974,.003),(2.,0.)]
UH=[(1.148,0.),(1.221,.038),(1.31,.206),(1.399,.463),(1.491,.791),(1.59,.986),(1.702,1.072),(1.797,1.114),(1.879,1.083),(1.952,1.029),(2.,1.)]
# The trailing shoe must clear the last riser *before* travelling across
# the broad landing. It performs nearly the same initial lift as a two-riser
# swing, but follows a longer arc forward and descends on the level.
TOP_OUT=[(1.143,0.),(1.20,.052),(1.28,.417),(1.358,.962),(1.428,1.237),
         (1.507,1.345),(1.60,1.333),(1.719,1.216),(1.816,1.129),(1.929,1.069),(2.,1.)]
DH=[(1.123,0.),(1.248,.048),(1.329,.081),(1.405,.1),(1.527,.051),(1.639,-.207),(1.719,-.44),(1.807,-.717),(1.935,-.954),(2.,-1.)]
# During stance the heel and forefoot never translate. Roll at the sole, not the ankle.
WP=[(0,-.322),(.118,-.125),(.212,0.),(.57,0.),(.787,.023),(.93,.112),(1.036,.251),(1.148,.531),(1.258,.822),(1.361,1.016),(1.491,.87),(1.66,.387),(1.773,.025),(1.896,-.267),(1.977,-.323),(2.,-.322)]
UP=[(0,.025),(.126,0.),(.77,0.),(.955,.072),(1.096,.269),(1.221,.608),(1.326,.807),(1.44,.852),(1.571,.645),(1.688,.355),(1.82,.116),(1.946,.047),(2.,.025)]
DP=[(0,.272),(.149,.054),(.251,0.),(.527,0.),(.738,.085),(.928,.212),(1.138,.337),(1.294,.512),(1.486,.561),(1.632,.499),(1.76,.418),(1.94,.336),(2.,.272)]
RP=[(0,-.07),(.163,-.011),(.258,0.),(.42,.118),(.607,.56),(.822,.978),(1.165,1.28),(1.365,1.),(1.656,.12),(1.811,-.141),(2.,-.07)]
def ease_cap(x,y,q=.016):
    return min(x,y)-max(0.,q-abs(x-y))**2/(4*q)
def smooth_filter(x,k):
    pad=max(1,len(k)//2)
    return np.convolve(np.pad(np.array(x),pad,mode='edge'),k,'valid')
class Gait:
    def __init__(self,pl,move,path,period,phase,gesture,first,last):
        self.mv=move;self.spec=pl.spec
        self.run=run=move=='run'
        self.rest=pl.rest;self.soles=pl.soles
        self.period=period
        self.phase=phase
        self.path=path
        self.gesture=gesture
        pl.ob['acting']=gesture
        self.pack=any(o.name.startswith('双肩包') for o in pl.ob.children)
        self.scale=pl.spec.stature/1.73
        self.hip=.5*(self.j('thigh.L')+self.j('thigh.R'))
        salt=pl.spec.name+'_'+str(getattr(path,'identity',round(phase,3)))+'_'+str(round(period,2))
        seed=int(hashlib.sha256(salt.encode('utf-8')).hexdigest()[:10],16)
        self.seed=seed;r=random.Random(seed)
        self.rhythm=r.uniform(-pi,pi)
        self.width=r.uniform(.042,.063)*self.scale*(.803 if run else 1.)
        self.asym=r.uniform(-.006,.006)
        self.yaw=r.uniform(.047,.139)*(.789 if run else 1.)
        self.power=r.uniform(.835,1.051)
        self.bend=r.uniform(.0,.069)+(.033 if self.pack else 0.)
        self.steep=path.path is not None
        self.flat=pl.spec.stature*min(.437,max(.204,path.stride/pl.spec.stature))
        self.stride=path.stride
        self.leg0=self.j('thigh.L').z-self.j('foot.L').z
        self.names,raw=clips()
        if run:
            key=r.choice(['35_17','35_20']);mode=key
            self.flat_curve=raw[key]
        else:
            key=r.choice(['08_03','07_01']) if path.stride>.65 or period<=12.94 else r.choice(['35_03','37_01','07_01'])
            second=r.choice(['37_01','35_03']) if key not in ['37_01','35_03'] else r.choice(['07_01','08_03'])
            influence=r.uniform(.182,.419)
            if path.stride<.48 and key=='07_01':influence=.66
            self.flat_curve=mix(raw[key],raw[second],influence)
            mode=f'{key}+{second}'
        self.ascend=mix(raw['83_28'],raw['83_34'],r.uniform(.14,.81))
        self.descend=raw['113_19']
        pl.ob['take']=mode+(' / 83_28+83_34,113_19' if self.steep else '')
        pl.ob['move']=move;pl.ob['period']=period;pl.ob['stride']=path.stride;pl.ob['phase']=phase
        pl.ob['marker_data']='CMU Graphics Lab · C3D'
        self.swing=r.uniform(.715,1.171)
        self.lag=r.uniform(-.136,.132)
        self.flexion=r.uniform(.00,.134)
        self.solve={};self.diameter={}
        self.reach={}
        for sign,s in [(1,'.L'),(-1,'.R')]:
            A,B,C=[self.j(n+s) for n in ('thigh','shin','foot')]
            self.reach[sign]=((B-A).length,(B-C).length)
            cloud=self.soles[s][0]
            xs=np.linspace(-.521,1.486,402)
            ds=np.sin(xs)[:,None]*cloud[:,1]+np.cos(xs)[:,None]*cloud[:,2]
            zs=-ds.min(axis=1)
            disp=np.r_[0.,np.cumsum((zs[:-1]+zs[1:])*(xs[1]-xs[0])*.5)]
            disp-=np.interp(0.,xs,disp)
            self.diameter[sign]=(xs,zs,disp,-float((cloud[:,1].max()+cloud[:,1].min())*.5))
        self.support=sum(self.reach[1])+float(np.interp(0.,*self.diameter[1][:2]))-self.hip.z
        self.first=first;self.last=last
        self.solve_all(first-8,last+8)
    def j(self,key):return self.rest[key][0]
    def stage(self,i):
        a,h=self.path.target(i)
        b,z=self.path.target(i+1)
        return clamp((z-h)/.156,-1,1)
    def flight(self,t):
        # Weighted grade on both sides of a landing. Blend in torso space first.
        s=t-1.317
        ix=floor(s)
        def window(k):
            return .202*self.stage(k-1)+.638*self.stage(k)+.16*self.stage(k+1)
        return mix(window(ix),window(ix+1),smooth(s-ix))
    def at(self,t):
        if self.steep:
            g=sum(self.flight(t+.12*i)*a for i,a in [(-2,.102),(-1,.236),(0,.324),(1,.236),(2,.102)])
        else:g=0.
        i=(t*128)%256
        j=floor(i)
        def take(arr):return mix(arr[j],arr[(j+1)%256],i-j)
        data=take(self.flat_curve)
        if abs(g)>.001:data=mix(data,take(self.ascend if g>0 else self.descend),abs(g))
        out=dict(zip(self.names,data))
        out['beat']=t
        out['incline']=g
        return out
    def gaitphase(self,f):
        t=self.phase+(f-self.first)/self.period
        # slight duration asymmetry on alternating strides; anchors remain at integer phases
        return t+.012*sin(t*pi)*sin(self.rhythm+t*.351)
    def pivot(self,i,sign):
        d,h=self.path.target(i)
        if self.steep:
            # Move each real shoe to the usable centre of its own tread.
            back,zb=self.path.target(i-1)
            front,zf=self.path.target(i+1)
            span=front-back
            offset=self.diameter[sign][3]
            if span<.74:offset+=.0035 if zf>zb else -.0026
        else:
            offset=self.stride*(.282 if self.run else .022)
        return d-offset,h
    def ankle(self,t,sign,base,run=False,sole=None):
        u=(t-(sign<0))%2;i=round(t-u)
        a,h=self.pivot(i,sign);b,z=self.pivot(i+2,sign)
        climb=clamp((z-h)/.145,-1,1)
        curb=getattr(self.path,'footway',None)
        if curb and abs(z-h)>.041:climb=1. if z>h else -1.
        up=max(0.,climb);down=max(0.,-climb)
        flat=1.-abs(climb)
        coming=self.stage(i-1) if self.steep else 0.
        going=self.stage(i+1) if self.steep else 0.
        landing=mix(coming,going,smooth((u-.31)/1.3))
        raw=self.observations[('L' if sign>0 else 'R')+'pitch']
        strength=clamp((b-a)/(1.408*self.scale),.54,1.044)
        p=herm(RP if run else WP,u)
        calibrated=mix(p,clamp(raw,-.481,1.47),.383 if run else .294)
        calibrated=mix(calibrated,p,smooth((u-.096)/.137)*(1.-smooth((u-(.406 if run else .642))/.2)))
        if not run:calibrated*=.713+.265*strength if p>0 else .643+.323*strength
        pitch=mix(calibrated,herm(UP if landing>=0 else DP,u),abs(landing))
        # Horizontal drift of the ankle arises solely from the support curve
        # while the shoe is on the floor. During flight forward velocity is free.
        x=herm(SOAR if run else WALK,u)*flat+up*herm(CLIMB,u)+down*herm(DESC,u)
        z0=h+herm(RH if run else WH,u)*flat*(.64+.36*strength)
        if up:
            profile=TOP_OUT if self.steep and going<.001 and self.stage(i)>(.44 if curb else .98) else UH
            z0+=up*(z-h)*herm(profile,u)
        if down:
            z0+=down*(h-z)*herm(DH,u)
            if self.steep and going<(-.44 if curb else -.98) and self.stage(i)>-.001:
                # Reaching down across the landing edge, let the sole leave
                # the lip before lowering the toes. Preserve both contacts.
                z0+=.021*smooth((u-1.28)/.222)*smooth((1.801-u)/.148)
        xs,zs,disp,offset=self.diameter[sign]
        delta=float(np.interp(pitch,xs,disp))
        level=float(np.interp(pitch,xs,zs))
        arc=sin(pi*x)**1.52
        wide=self.width+.01643*arc+self.asym*sign
        ankle_grade=abs(climb)
        if self.steep:
            incoming=.5*(abs(coming)+abs(self.stage(i)))
            outgoing=.5*(abs(going)+abs(self.stage(i+2)))
            ankle_grade=mix(incoming,outgoing,smooth((u-1.27)/.501))
        theta=sign*(self.yaw+.02053*arc)*(1.-.21*ankle_grade)
        yaw=rotz(theta)
        p=v(sign*wide,-mix(a,b,x),z0+level+.00017)+yaw@v(0,-delta)
        q=yaw@Q(X,pitch)
        if curb:
            # Grade is continuous up to the first riser, then discrete.
            # A short riser must lift the sole all the way to its surface.
            n,B,slope=curb
            blend=mix(float(n*a < -B),float(n*b < -B),smooth(x))
            q=Q(X,-atan2(n*slope,1.)*blend)@q
            p.z+=blend*(B-n*p.y)*slope
        if self.steep:
            # Clear the actual nosing with the entire toe. Every intermediate landing
            # is level, even when the next step changes direction or height.
            pts=sole[0]@np.array(q.to_matrix()).T+np.array(p)
            y=-pts[:,1]
            delta=0.
            for k in range(i-2,i+4):
                d0,h0=self.path.target(k)
                d1,h1=self.path.target(k+1)
                if abs(h1-h0)<.002:continue
                if h1>h0:
                    lip=getattr(self.path,'boundaries',{}).get(k,d1-.5*min(d1-d0,self.stride))
                    mask=y>lip-getattr(self.path,'lip',.004)
                    hcheck=h1
                else:
                    lip=getattr(self.path,'boundaries',{}).get(k,d0+.5*min(d1-d0,self.stride))
                    mask=y<lip+getattr(self.path,'lip',.004)
                    hcheck=h0
                if np.any(mask):
                    delta=max(delta,hcheck+.00025-float(pts[mask,2].min()))
            if curb:
                sidewalk=(n*y < -B)
                if np.any(sidewalk):
                    gaps=pts[sidewalk,2]-(n*y[sidewalk]+B)*slope
                    delta=max(delta,.00022-float(gaps.min()))
            p.z+=delta
        return p,q@Q(X,sole[1])
    def raw(self,f):
        t=self.gaitphase(f)
        v0=self.at(t);self.observations=v0
        v0['frame']=f
        g=v0['incline']
        sc=self.scale
        # Pelvic yaw, obliquity and sagittal tilt.
        pelvis=rotz(v0['pelvis_yaw']*.967)@Q(Y,v0['pelvis_roll']*.843)@Q(X,.049+v0['pelvis_pitch']*.58+.043*g)
        vertical=v0['lift']*sc
        sidestep=v0['sway']*sc
        shift=v0['travel']*.772
        offset=.51
        if self.steep:
            offset+=.156+.101*max(g,0)
            # Use a short symmetric kernel across changes of tread depth.
            speed=sum(self.path.at(t-offset+j*.167)[0]*k for j,k in [(-2,.077),(-1,.24),(0,.366),(1,.24),(2,.077)])
            k=floor(t);u=t-k
            h=self.path.target(k-1)[1];z=self.path.target(k)[1];w=self.path.target(k+1)[1]
            if z>=h-.001:
                start=mix(h,z,smooth((u-.051)/.698))
            else:
                start=mix(h,z,.796+.204*smooth(u/.386))
            start+=min(0.,w-z)*.796*smooth((u-.374)/.626)
            lift=start
        else:
            speed,lift=self.path.at(t-offset)
            if self.run:speed+=.042
        if self.run:
            delta=.806*vertical-.068*sc
        else:
            reach=clamp(self.stride,.0,.78)
            T=.5+.5*cos(tau*(t-.057))
            drop=.0193*sc+reach*reach*.101/sc*T**1.39
            level=-drop+vertical*.193+.001*sc*cos(tau*(t-.026))
            ascent=vertical*.53-.014*sc
            descent=vertical*.23-.035*sc
            delta=mix(level,ascent if g>0 else descent,abs(g))
        delta+=(self.support+.0104*sc)*(.831 if not self.run else .631)
        pos=v(sidestep,-speed-shift,lift+self.hip.z+delta)
        feet={};cap=1.e6
        for sign,side in [(1,'.L'),(-1,'.R')]:
            U,F=self.j('thigh'+side),self.j('foot'+side)
            pair=self.path.ankle(t,sign,F,self.run,self.soles[side])
            feet[side]=pair
            hipDelta=pelvis@(U-self.hip)
            delta=pair[0]-pos-hipDelta
            l1,l2=self.reach[sign]
            op=(t-(sign<0))%2.
            target=.00447+.01253*(.5+.5*cos(tau*(op-.196)))**2 if op<1.515 else .00447+.008*smooth((op-1.926)/.183)
            radius=l1+l2-sc*(.01815 if self.run else mix(target,.0063,abs(g)))
            limit=pair[0].z+sqrt(max(.005,radius*radius-delta.x**2-delta.y**2))-hipDelta.z
            cap=ease_cap(cap,limit,.015)
        if self.run:
            pos.z+=.0011*sc
        pos.z=min(pos.z,cap+.069)
        return t,v0,pos,pelvis,feet,cap
    def solve_all(self,start,end):
        self.path.drive=self
        try:poses=[self.raw(f) for f in range(start,end+1)]
        finally:self.path.drive=None
        values=np.array([p[2].z for p in poses])
        ceilings=np.array([p[5] for p in poses])
        # C2-like smoothing of the root respecting the exact support bounds. Solve
        # several samples ahead rather than clipping a straight knee on the fly.
        alpha=(.785 if self.run else 3.154)*(self.period/(8.7 if self.run else 14.))**4
        alpha=min(alpha,9.5)
        z=np.minimum(values,ceilings)
        d2=np.array([1.,-4.,6.,-4.,1.])
        for j in range(260):
            penalty=np.convolve(z,d2,'same')
            penalty[:2]=0.;penalty[-2:]=0.
            z=np.minimum(z+((values-z)-alpha*penalty)*(.886/(1.+16.*alpha)),ceilings-.000485)
        for f,sol,h in zip(range(start,end+1),poses,z):
            t,m,p,pel,feet,cap=sol;p.z=h
            torso=self.rib(t,m)
            self.solve[f]=(t,m,p,pel,feet,torso)
    def rib(self,t,m):
        g=m['incline']
        tilt=.037+self.bend+.111*max(0.,g)+.015*min(0.,g)+(.179 if self.run else 0.)
        yaw=m['shoulder_yaw']*(.98 if self.run else .85)+.008*sin(t*1.076+self.rhythm)
        roll=m['shoulder_roll']*.91-.296*m['sway']
        forward=tilt+m['lean']*.69
        if self.gesture=='adjust':
            yaw+=.066*bell(m['frame']-132,19.)-.026*bell(m['frame']-189,13.)
            roll-=.045*bell(m['frame']-144,8.)
            forward+=.026*bell(m['frame']-151,12.)
        return rotz(yaw)@Q(Y,roll)@Q(X,forward)
    def orient_head(self,head,m):
        return rotz(m['head_yaw']*.712)@Q(Y,m['head_roll']*.68)@head@Q(X,m['nod']*.552+.042*max(0,m['incline']))
    def arm(self,sign,m,side,sho,la,lb,torso):
        k='L' if sign>0 else 'R'
        def dvec(what):return v(*(m[k+what+i] for i in 'xyz'))
        upper=dvec('upper');lower=dvec('lower')
        down=max(0.,-m['incline'])
        bias=self.lag+.022*sin(m['beat']*.849+self.rhythm)
        gesture=sign*cos(pi*(m['beat']-bias))
        assist=self.swing*(.95+sign*.092*sin(self.rhythm))
        # Outside markers lie on the sleeve, while IK drives the elbow and wrist centres.
        amount=self.power
        if self.run:
            u=v(sign*clamp(sign*upper.x,.139,.296),upper.y*(.796+.204*assist)+.141*(assist-.46)*gesture+.032,upper.z).normalized()
            w=v(sign*clamp(sign*lower.x,-.375,.08),lower.y,lower.z-.086*assist*gesture).normalized()
        else:
            energy=(.858+.227*assist+.145*sign*self.asym)*amount
            climb=max(0,m['incline'])
            linger=.193*climb
            uy=upper.y*energy-.428*linger+.080*assist*gesture+.196*down*gesture*assist+self.flexion*.622+.055
            wy=lower.y*energy-.281*linger+.065*assist*gesture+.19*down*gesture*assist-self.flexion*.416+.045
            # The climbing elbow flexes as the opposite knee is raised. The arm
            # that clears a strapped bag has a slightly steeper return arc.
            uy+=climb*(.106*assist*gesture+.055)
            wy+=climb*(.137*assist*gesture-.131-.061*self.flexion)
            left=clamp(sign*upper.x*.773,.136,.313)
            laxis=clamp(sign*lower.x*.366-.045,-.16,.141)
            u=v(sign*left,uy,min(-.49,upper.z)).normalized()
            w=v(sign*laxis,wy,min(-.541,lower.z)).normalized()
            if w.y>u.y-.088:w.y=u.y-.088;w.normalize()
        el=sho+u*la
        wr=el+w*lb
        return el,wr
    def relaxed(self,side,sign,elbow,wrist,q,m):
        # A slightly cupped palm. PIP bends more than DIP. The little finger
        # wraps further than the index. A runner keeps a loose fist.
        a=(wrist-elbow).normalized()
        towards=v(-sign,-.07,-.05)
        axis=a.cross(towards).normalized()
        inward=axis.cross(a).normalized()
        toward_thumb=axis*(-sign)
        flex=.059*sin(self.rhythm+m['pelvis_yaw']*5.4)
        joints={}
        for finger in range(1,6):
            if finger==1:
                lines=[a*.7+inward*.71+toward_thumb*.13,a*.86+inward*.28-toward_thumb*.12,a*.82+inward*.09-toward_thumb*.43]
                if self.run:lines=[a*.7+inward*.851+toward_thumb*.06,a*.51+inward*.81-toward_thumb*.52,-a*.31+inward*.47-toward_thumb*.74]
            else:
                bend=([.845,1.91,2.681] if self.run else [.292,.741,1.002])
                lines=[]
                for n,k in enumerate(bend):
                    theta=k+.043*(finger-2)+flex
                    spread=[0,0,.027,.007,-.01,-.043][finger]
                    lines.append((a*cos(theta)+inward*sin(theta)+toward_thumb*spread).normalized())
            joints[finger]=lines
        if self.gesture=='adjust' and sign>0:
            rot,joints=self.shoulder_grip(q,joints,m)
            return [rot,joints]
        return [q,joints]
    def lift(self,f):
        return smooth((f-106)/23.)*(1.-smooth((f-169)/24.))
    def snug(self,f):
        return bell(f-143.3,7.153)
    def adjust(self,el,wr,sho,chest,torso,A,B,C,m):
        from actors import ik
        f=m['frame']
        power=self.lift(f)
        if power<.00001:return el,wr
        from kit import loading
        off,rock=loading(self.spec,m['beat'],(f-self.first)/24.,f,self.steep,True)
        p=chest+torso@(v(0,.009,0)+off+rock@v(.173,-.25,.187))
        hand,grip=ik(A,B,C,sho,p,torso@v(.731,-.05,-1.477))
        r=(el-sho).normalized().slerp((hand-sho).normalized(),power)*(el-sho).length
        s0=wr-el;s1=grip-hand
        mid=torso@v(.045,-1.,-.126).normalized()
        mid=(s0.normalized().slerp(mid,power*2.) if power<=.5 else mid.slerp(s1.normalized(),2.*power-1.))*s0.length
        self.grasp_frame=torso@rock
        return sho+r,sho+r+mid
    def shoulder_grip(self,q,joints,m):
        f=m['frame'];a=smooth((f-108)/20.)*(1.-smooth((f-170)/21.))
        if a<.0001:return q,joints
        from actors import align
        torso=self.grasp_frame
        centre=self.j('digits.L')-self.j('palm.L')
        span=self.j('finger2-1.L')-self.j('finger5-1.L')
        aim=align(centre,torso@v(-.68,.096,.745),span,torso@v(.702,.142,.715))
        for finger in range(1,6):
            if finger==1:
                curve=[(.184,.097,.798),(.031,.797,.511),(-.511,.637,.043)]
            else:
                curve=[(-.823,.526,.516-.053*finger),(-.241,.893,.239),(.725,.615,-.195)]
            # Interpolate grasp directions in the rotating palm; a turn through
            # the opposite direction in world space can flip a distal phalanx.
            hand=q.slerp(aim,a)
            joints[finger]=[hand@((q.inverted()@j.normalized()).lerp(aim.inverted()@torso@v(*u).normalized(),a).normalized()) for j,u in zip(joints[finger],curve)]
        return q.slerp(aim,a),joints

class Pause(Gait):
    """A planted listening pose. Weight settles over a preferred leg. Eyes and
    respiration are separate from the small, nonperiodic shifts of balance."""
    def __init__(self,pl,phase,gesture,first,last):
        self.run=False;self.rest=pl.rest;self.gesture=gesture
        self.hip=.5*(self.j('thigh.L')+self.j('thigh.R'))
        self.pack=any(o.name.startswith('双肩包') for o in pl.ob.children)
        key=pl.spec.name+' '+str(round(pl.base.x,2))+' '+str(round(phase,2))
        rng=random.Random(int(hashlib.sha256(key.encode('utf-8')).hexdigest()[:13],16))
        self.rhythm=rng.uniform(-pi,pi)
        self.swing=rng.uniform(.71,1.17)
        lead=rng.choice([-1,1])
        if gesture=='strap':lead=1
        width=rng.uniform(.081,.123);gap=rng.uniform(.081,.136)
        if gesture=='strap':gap=.143
        relax=rng.uniform(.035,.068)
        yaw=rng.uniform(-.108,.12);oblique=rng.uniform(.054,.095)
        scale=pl.spec.stature/1.73
        feet={};lengths={}
        for side,sign in [('.L',1),('.R',-1)]:
            U,L,F=[self.j(k+side) for k in ('thigh','shin','foot')]
            sole,base=pl.soles[side]
            lengths[side]=(L-U).length+(F-L).length
            z=.000223-float(sole[:,2].min())
            planted=lead==sign
            p=v(sign*(width+(.007 if planted else 0.))*scale,(.024 if planted else -gap)*scale,z)
            feet[side]=(p,rotz(sign*rng.uniform(.046,.206 if planted else .326))@Q(X,base))
        self.solve={}
        for f in range(first-5,last+6):
            t=(f-first)/24.
            phi=t*self.swing+self.rhythm
            h=phi*.206+.025*sin(1.23*phi)
            balance=lead*(relax+.011*sin(phi*1.443)+.0051*sin(phi*2.511))
            lean=-lead*oblique-.019*sin(phi*1.433)
            spine=rotz(yaw*.66+.049*sin(.938*phi))@Q(Y,-lean*.234+.023*sin(.88*phi))@Q(X,.037+.012*cos(1.17*phi))
            pelvis=rotz(yaw+.013*sin(phi))@Q(Y,lean)@Q(X,.041)
            root=v(balance*scale,-.006+.009*cos(.73*phi),0)
            cap=100.
            for side,sign in [('.L',1),('.R',-1)]:
                hip=root+pelvis@(self.j('thigh'+side)-self.hip)
                diff=feet[side][0]-hip
                reach=lengths[side]-(.00141+.00058*sin(1.79*phi) if sign==lead else .00473)
                cap=ease_cap(cap,diff.z+sqrt(max(.002,reach*reach-diff.x**2-diff.y**2)),.005)
            root.z=cap
            markers={'incline':0.,'beat':phi,'pelvis_yaw':yaw,'lean':lean}
            self.solve[f]=(h,markers,root,pelvis,feet,spine)
        pl.ob['idle']='承重腿 / '+('左' if lead==1 else '右')
    def orient_head(self,head,m):
        return head@Q(Y,m['lean']*.306)@Q(X,.023*sin(m['beat']*1.699))
    def arm(self,sign,m,side,sho,la,lb,torso):
        h=m['beat']
        angle=.132+sign*(.056*sin(.907*h)+m['pelvis_yaw']*.519)
        bend=.313+sign*.115*cos(1.341*h)+.032*sin(h*.807)
        elbow=sho+v(sign*.194,sin(angle),-cos(angle)).normalized()*la
        wrist=elbow+v(-sign*.04,sin(angle-bend),-cos(angle-bend)).normalized()*lb
        return elbow,wrist
