"""The lower west hall and elevated east block. Design drawing, not as-built survey."""
from geo import *
def crop(xy,low=-99.,high=99.):
    p=xy
    for cut,sgn in [(low,1),(high,-1)]:
        out=[]
        for a,b in zip(p,p[1:]+p[:1]):
            k0=(a.x-cut)*sgn>=0;k1=(b.x-cut)*sgn>=0
            if k0:out.append(a)
            if k0!=k1:out.append(a.lerp(b,(cut-a.x)/(b.x-a.x)))
        p=out
    return p
def ridge(g,a,b,run,rise):
    m=('45657c',.317)
    d=(b-a).normalized();u=v(d.y,-d.x,0.)
    end=u*run-Z*rise
    g.extrude(m,[a,b,b+end,a+end],.068*Z)
    n=round((b-a).length/.183)
    for i in range(n+1):
        p=mix(a,b,i/n)
        g.cylinder(('446e86',.224),p+.069*Z,p+.069*Z+end,.0412,8)
    g.beam('paint',a+end,b+end,.149,.114)
    g.beam('paint',a+Z*.092,b+Z*.092,.141,.129)
def make(g,xy):
    # The 2020 west addition is a single storey with a band of clerestory lights.
    for z,h in [(7.814,.361),(11.978,.357)]:g.extrude('paint',[p+Z*z for p in crop(xy,-21.86)],Z*h)
    # Partial service floor, recessed on the uphill side. Upper rooms are proxies.
    g.block('paint',9.176,32.074,-12.867,-2.736,12.284,15.561)
    g.block('paint',9.086,32.262,-12.981,-2.577,15.514,15.761)
    for j in range(9):
        x=10.78+2.445*j
        g.box('darkglass',v(x,-2.702,13.896),(1.736,.091,1.387))
        for k in [-1,0,1]:g.box('iron',v(x+k*.855,-2.633,13.899),(.054,.084,1.408))
    for j in range(9):
        # exposed, elevated windows on the western side of the lower roof
        y=-13.721+3.124*j
        g.block('paint',-54.151,-53.901,y-1.562,y+1.562,-.45,4.188)
        if j in (0,1,7,8):
            g.box(('485054',.217,.217),v(-54.186,y,2.13),(.08,2.984,3.017))
            g.box('iron',v(-54.239,y,2.136),(.045,.065,3.022))
        else:
            g.box('darkglass',v(-54.184,y,1.618),(.084,3.145,3.314))
            for i in [-1,0,1]:
                g.box('steel',v(-54.293,y+i*1.369,1.616),(.087,.062,3.284))
            g.box('steel',v(-54.236,y,2.586),(.086,2.966,.064))
    g.block('paint',-54.077,-23.003,-18.583,-18.21,0,4.32)
    g.block('paint',-23.259,-22.826,9.923,19.137,0,4.303)
    a=v(-54.103,15.536,0.);b=v(-23.203,19.112,0.)
    az=atan2(b.y-a.y,b.x-a.x);q=rotz(az)
    g.box('paint',(a+b)*.5+Z*2.036,((a-b).length,.317,4.466),q)
    for j in range(11):
        p=mix(a,b,j/10.)
        g.box('paint',p+q@v(0,.197,2.148),(.373,.72,4.31),q)
        if j<10:
            pp=mix(a,b,(j+.5)/10.)
            g.box('darkglass',pp+q@v(0,.181,2.151),(1.702,.098,1.39),q)
            g.box('paint',pp+q@v(0,.316,1.417),(1.883,.253,.119),q)
            for w in [-.81,0,.81]:g.box('iron',pp+q@v(w,.261,2.151),(.047,.111,1.403),q)
    g.block('paint',-53.98,-53.66,-18.58,-15.21,-.2,4.273)
    g.block('paint',-54.13,-53.61,12.835,15.487,-.2,4.273)
    for s in [-1,1]:
        g.box('base_stone',v(-54.733,-1.31+8.168*s,2.404),(1.827,.836,5.629))
        g.box('paint',v(-54.727,-1.31+8.168*s,5.143),(1.943,.922,.176))
        g.box('paint',v(-55.76,-1.33+s*5.61,1.91),(.339,.514,3.91))
    ridge(g,v(-54.051,6.705,4.47),v(-54.051,-9.31,4.47),2.317,.694)
    g.block('granite',-56.618,-53.997,-9.777,7.018,-.53,.017)
    for j in range(4):
        x=-56.59-.33*j
        g.block('step',x-.33,x,-9.754,7.004,-.674,-.13*(j+1))
    for y in [6.964,2.511,-9.582]:
        for x,z in [(-56.47,0),(-57.931,-.506)]:
            g.cylinder('steel',v(x,y,z),v(x,y,z+1.),.027,8)
        g.cylinder('steel',v(-56.47,y,1.0),v(-57.931,y,.493),.028,8)
    # Daylight monitor on top of the low hall.
    g.block('darkglass',-40.331,-28.292,-10.641,8.444,4.182,5.893)
    g.block('paint',-40.758,-27.878,-11.212,8.925,5.813,6.017)
    for j in range(19):
        y=mix(-10.59,8.415,j/18.)
        for x in [-40.32,-28.286]:
            g.box('paint' if j%6==0 else 'iron',v(x,y,5.025),(.138,.132 if j%6==0 else .062,1.731))
    for j in range(12):
        x=mix(-40.3,-28.27,j/11.)
        g.box('iron',v(x,8.469,5.044),(.072,.08,1.588))
    # Parapet / slope eave over the fan-shaped school dining side.
    for x,y,u,t in [(-21.8,10.,-16.5,9.851),(-16.5,9.851,-5.962,13.37),(-5.962,13.37,5.016,16.72),(5.016,16.72,15.521,18.192),(15.521,18.192,20.762,18.211),(20.762,18.211,38.806,16.761),(38.806,16.761,54.931,14.31)]:
        ridge(g,v(u,t,12.284),v(x,y,12.284),1.446,.473)
