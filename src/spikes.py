"""Lasted running shoes, fitted to each actor's anatomical markers.
Coordinates above ground include the neutral foot pitch measured by Player.
A segmented rubber sole, mesh tongue, eyelets, crossover lacing, binding, independent socks.
"""
from geo import *
import mats
from functools import lru_cache
@lru_cache(None)
def fabric(color,kind='网眼'):
    m,n=mats.make('田径 / '+kind+' '+color,color)
    a=n.coord()
    noise=n.noise(a,227.,3,.627)
    color1=n.tint(color,n.mix('b2aeac','fffbfa',noise),.678)
    if kind in ['针织','网眼']:
        x,y,z=n.split(a)
        d=n.math('SINE',n.mul(n.add(y,x),3671))
        e=n.math('SINE',n.mul(n.add(z,n.mul(x,.64)),3151))
        yarn=n.mul(n.mul(d,e),.5)
        color1=n.mix(color1,'746755',n.ramp(yarn,.167,.45,0.,.187))
        nr=n.bump(yarn,.00043,.481,n.bump(noise,.00025,.6))
    else:nr=n.bump(noise,.00048,.641)
    n.output(n.pbr(color1,.672 if kind!='包边'else .372,nrm=nr,**{'Sheen Weight':.143 if kind!='包边'else .042}))
    return m
def palette(i):
    return [('e5e2ce','3f494b','de7240','d3be81','f6ecd4','645643'),
            ('fff7e6','eef0df','d76b4a','2d6662','f4e6bd','414945'),
            ('ded6b9','364c62','f4eed4','6889a1','c5d4cf','22313e'),
            ('e8e3c7','c8e6ea','214361','528594','e9d8aa','344655')][i%4]
def at(ctrl,u):
    return float(np.interp(u,*ctrl))
def build(spec,x,rest,labels):
    g=Mesh();weights=[]
    foam,mesh,tape,trim,cord,outsole=palette(spec.sports-1)
    top=fabric(mesh);welt=fabric(foam,'缓震');rubber=fabric(outsole,'橡胶');print0=fabric(tape,'包边')
    quarter=fabric(trim,'包边');lace=fabric(cord,'鞋带');sock=fabric('dddcd0','针织')
    K=spec.stature/1.73
    # sections normal to the long axis. Relief decreases at the heel
    # because the capture has a pitched foot in the standing reference.
    sect=[0.,.025,.071,.128,.187,.265,.336,.442,.562,.678,.766,.867,.94,.979,1.]
    profile=lambda vals:(sect,vals)
    widths=profile([.148,.467,.696,.863,.972,1.,.991,.932,.808,.773,.832,.853,.707,.478,.171])
    uplift=profile([.0158,.0126,.0073,.00224,.00074,.0,.00004,.00006,.0011,.0034,.0013,.00045,.0004,.0028,.0076])
    heights=profile([.031,.036,.042,.049,.051,.055,.059,.068,.084,.093,.081,.08,.083,.078,.057])
    offset=profile([-.023,-.059,-.04,.008,.039,.062,.081,.093,.091,.065,.051,.073,.078,.063,.047])
    def commit(side,sock_weight=0.):
        delta=len(g.verts)-len(weights)
        w=np.zeros((delta,len(labels)),'f')
        w[:,labels.index('foot'+side)]=1.-sock_weight
        w[:,labels.index('shin'+side)]=sock_weight
        weights.extend(w)
    for sign,side in [(1,'.L'),(-1,'.R')]:
        cloud=x[(x[:,0]*sign>0)&(x[:,2]<.124)]
        front=cloud[:,1].min()-.002;length=cloud[:,1].ptp()+.004 if hasattr(cloud[:,1],'ptp') else np.ptp(cloud[:,1])+.004
        length=float(length)
        width=float(np.ptp(cloud[:,0]))*.498
        ankle=rest['foot'+side][0];knee=rest['shin'+side][0]
        base=ankle.x+sign*.0027*K
        n=43
        def cen(u):
            return v(base+sign*width*at(offset,u),front+u*length,.00146*K+.1012*length*(u-.303))
        def up(u):
            return at(uplift,u)*K
        def outer(u):
            return width*at(widths,u)
        def heel(u):
            return K*(.0238+.0084*smooth((u-.36)*1.877))
        def rail(u,s,z,scale=1.0):
            return cen(u)+v(outer(u)*s*scale,0,z)
        # Split tread with longitudinal channels and rocker. Separate spring
        # at toe and heel. The lowest tread always lies on the calibration plane.
        trace=np.linspace(0.,1.,n)
        profile0=[(.002,.927),(.003,.971),(.005,1.008),(.007,1.038)]
        def foamed(u):
            h=heel(u);j=up(u)
            return [(j+t*K,b)for t,b in profile0]+[(h*.632+.652*j,1.057),(h*.864+.459*j,1.013),
                    (h*.882+.458*j,.968),(h+.279*j,.991),(h+.281*j,.893)]
        pairs=[(-1,i)for i in range(9)]+[(1,i)for i in range(8,-1,-1)]
        rows=[]
        for u in trace:
            s=foamed(u)
            rows.append([rail(u,sign0*s[k][1],s[k][0])for sign0,k in pairs])
        g.grid(welt,rows,wrap=True,sm=True,caps=True)
        for j in range(22):
            a=(j+.114)/22;b=(j+.925)/22
            for flip in [-1,1]:
                outer1=.963 if j<10 or j>14 else .77
                mm=print0 if j in [1,17,18]else rubber
                outline=[]
                for t,w0 in [(a,.044),(b,.059),(b,outer1*.664),(b-.005,outer1),(a+.005,outer1),(a,outer1*.695)]:
                    k=t+.005*flip*w0
                    outline.append(rail(k,flip*w0,up(k)))
                g.extrude(mm,outline,Z*(.00426*K))
        # Knitted upper arched across the vamp, with a small rounded toe spring.
        def center(u,s):
            ztop=K*at(heights,u)
            low=heel(u)+.235*up(u)-.0028*K
            return rail(u,s*.92,mix(low,ztop,max(.0,1.-abs(s)**2.52)**.606))
        rs=np.linspace(-1.,1.,21)
        g.grid(top,[[center(u,s)for s in rs]for u in trace])
        for t in [0.,1.]:
            g.face(quarter,[center(t,s)for s in rs])
        for s in [-1,1]:
            def edge(u,h,dr=0.):
                q=center(u,s*h)
                outward=v(s*h,0,1.-h).normalized()
                return q+outward*dr*K
            # Broad reinforced toe bumper. Quarter support panel narrows at the midfoot.
            for a,b,h,m in [(.0,.181,.57,quarter),(.484,.719,.665,top),(.792,1.,.594,quarter)]:
                net=[]
                for j in range(11):
                    u=mix(a,b,j/10)
                    val=h+(.936-h)*smooth(j/10) if a==0 else h+.146*sin(j*pi/10)
                    net.append([edge(u,mix(val,.987,t),.00173)for t in np.linspace(0.,1.,6)])
                g.grid(m,net,flip=s<0)
                g.tube(lace,[x[0] for x in net],.00069*K,6)
            # Reflective curved chevron follows the cut at the outer quarter.
            for k in range(2):
                grid=[]
                for j in range(22):
                    t=j/21.
                    u=.265+.564*t
                    h=.938-.306*smooth(t)*(.654+.346*cos(t*6.))+.086*k
                    grid.append([edge(u,h-.024*cos(j*.211),.00244),edge(u,min(.981,h+.05*sin(t*pi)**.59),.00244)])
                g.grid(print0 if not k else lace,grid,flip=s<0)
            lip=[rail(u,s*.975,heel(u)+.313*up(u))for u in trace]
            g.tube(lace,lip,.00136*K,6)
            band=[rail(u,s*1.035,heel(u)*(.734+.099*sin(11.*u))+.493*up(u))for u in trace[2:-2]]
            g.tube(quarter if s==sign else print0,band,.00091*K,6)
        # Fabric tongue, raised binding at the instep, real lace crossovers and bow.
        g.grid(top,[[center(u,z)+Z*.0014*K for z in np.linspace(-.514,.514,7)]for u in np.linspace(.373,.709,14)])
        for sign0 in [-1,1]:
            path=[center(u,.461*sign0)+Z*.0029*K for u in np.linspace(.357,.652,15)]
            g.tube(quarter,path,.0031*K,8)
        for j in range(6):
            a=.389+.043*j;b=a+.042
            for si in [-1,1]:
                path=[center(mix(a,b,u),si*(.423-.846*u))+Z*(.00467+.00095*si+.00067*sin(u*pi))*K for u in np.linspace(0.,1.,11)]
                g.tube(lace,path,.0018*K,8)
                g.ring(rubber,path[0]-Z*.0011,Z,.00291*K,.00067*K,12,5)
        knot=center(.639,0)+Z*.0068*K
        g.ball(lace,knot,(.0067*K,.0039*K,.0048*K),12,7)
        for si in [-1,1]:
            loop=[v(0,0,0),v(si*.023,-.014,.006),v(si*.034,-.01,.002),v(si*.026,-.001,.002),v(si*.011,.003,.003),v(0,0,0)]
            g.tube(lace,[knot+p*K for p in curve(loop,4)],.00151*K,8)
            g.tube(lace,[knot+p*K for p in curve([v(),v(si*.017,-.009,.006),v(si*.039,-.004,-.009),v(si*.049,.004,-.039)],4)],.00131*K,7)
        collar=cen(.806)+Z*.078*K
        g.tube(quarter,[collar+v(.034*K*cos(u),.032*K*sin(u),.0028*K*cos(u*2))for u in np.linspace(0.,2*pi,38)],.0058*K,8)
        commit(side)
        # Flexible sock keyed to foot at the bottom, and entirely to shin at cuff.
        rows=[];w0=[]
        for z in [.058,.067,.078,.086,.097,.109,.125,.146,.15,.166,.18,.188,.201,.207,.212]:
            t=smooth((z-.069)/.066)
            center0=ankle.lerp(knee,clamp((z*K-ankle.z)/(knee.z-ankle.z)))
            center0.y+=K*(.001+.005*cos((z-.18)*47));center0.z=z*K
            radius=K*float(np.interp(z,[.059,.082,.1,.145,.177,.212],[.038,.036,.032,.0268,.0222,.0196]))
            rows.append([center0+v(radius*cos(u),radius*1.085*sin(u),.00091*K*sin(3*u))for u in np.arange(26)*tau/26])
            w0.append(t)
        for j in range(len(rows)-1):
            g.grid(sock if j not in [5,7]else quarter,rows[j:j+2],wrap=True)
            commit(side,w0[j])
            for k in range(26):
                a=weights[-1-k]
                a[labels.index('foot'+side)]=1.-w0[j+1]
                a[labels.index('shin'+side)]=w0[j+1]
    me=g.mesh(spec.name+' / 跑鞋、弹力泡棉、鞋带和袜口')
    return me,np.asarray(weights,'f')

def stripes(n,c,surface,spec):
    # A knitted ankle band and a pair of narrow reflective bands on the jogging tops.
    x,y,z=n.split(surface)
    z=n.mul(z,1.73/spec.stature)
    xx=n.math('ABSOLUTE',x)
    def band(a,b):
        return n.mul(n.ramp(z,a,a+.0018),n.ramp(z,b-.0015,b,1.,0.))
    ripple=n.mul(n.noise(n.scale(surface,(76.,39.,18.)),2.87,3,.467),.0031)
    z=n.add(z,ripple)
    dark=band(.118,.177)
    light=n.add(band(.171,.174),band(.181,.186))
    ink=['3b4c59','263842','324f68','344560'][(spec.sports-1)%4]
    c=n.mix(c,ink,dark)
    c=n.mix(c,'d1d9c8',n.mul(light,.721))
    hem=n.add(band(.903,.909),band(.913,.916))
    c=n.mix(c,'d6cabe',n.mul(hem,.46))
    return c
