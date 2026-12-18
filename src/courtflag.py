"""Flag on the wall above Gate 912. Positional keys and material remain editable.
Construction sheet is expressed as a 30 x 20 unit vector field, on both faces."""
from hallstone import *
@lru_cache(None)
def fabric():
    m,n=mats.make('运动场 / 旗绸与五星缝线','da291c')
    co=n.coord('UV');x,y,_=n.split(co);x=n.mul(x,30.);y=n.mul(y,20.)
    cover=0.
    for cx,cy,r in [(5,5,3),(10,2,1),(12,4,1),(12,7,1),(10,9,1)]:
        # measured from the hoist and top. +v here means *down*.
        a=n.add(x,-cx);b=n.add(y,-cy)
        dr=n.math('SQRT',n.add(n.mul(a,a),n.mul(b,b)))
        base=-pi*.5 if r==3 else atan2(5-cy,5-cx)
        phi=n.add(n.math('ARCTAN2',b,a),-base)
        beta=n.math('ARCCOSINE',n.math('COSINE',n.mul(5.,phi)))
        edge=n.mul(dr,n.math('COSINE',n.add(tau*.2,n.mul(-.2,beta))))
        star=n.ramp(edge,r*cos(tau*.2)-.003,r*cos(tau*.2)+.003,1.,0.)
        cover=n.math('MAXIMUM',cover,star)
    yarn=n.noise(co,1163.,2,.477)
    edge=n.math('LESS_THAN',x,.137)
    c=n.mix(n.mix('df1511','ffed42',cover),'fff5ed',edge)
    n.output(n.thin(c,.253,.51,nrm=n.bump(yarn,.000141,.349),**{'Sheen Weight':.098}))
    return m
FL=2.4;FH=1.6;PX=P.basex-.071;PY=-P.tread+.671;ZT=D+12.176
def position(u,v0,t):
    # u, v0 are broadcastable arrays, v0 increases downward. Integrate a unit
    # tangent along every weft so there is almost no longitudinal stretch.
    s=t*1.015
    a=2*np.pi*(u*1.157-s*.804)+.382*v0+.287*np.sin(t*2.72)
    b=2*np.pi*(u*2.661-s*1.393)-v0*.536+1.332
    ripple=np.sin(15.687*u-9.49*t-1.27*v0)
    yaw=(-.392+.113*np.sin(1.079*s)+.418*np.sin(a)+.187*np.sin(b)+.047*u*ripple)
    pitch=(-.132-.254*u-.076*np.sin(3.155*s)+.102*np.sin(.803*a)+.098*np.cos(b)+.176*u*np.sin(6.738*u-4.877*s+v0*1.02))
    dx=np.cos(yaw)*np.cos(pitch);dy=np.sin(yaw)*np.cos(pitch);dz=np.sin(pitch)
    def integral(x):
        res=np.zeros_like(x)
        res[:,1:]=np.cumsum(.5*(x[:,:-1]+x[:,1:])*FL/(x.shape[1]-1),axis=1)
        return res
    x=integral(dx)+.057
    y=integral(dy)+.017*np.sin(16.13*v0+u*2.619-t*3.197)*np.minimum(u*7.,1.)
    z=integral(dz)-FH*v0+.016*u*np.cos(16.725*v0+4.33*t)
    return np.stack((x,y,z),axis=2).reshape((-1,3)).astype(np.float32)
def staff(g):
    base=v(PX,PY,D);cap=v(PX,PY,ZT)
    g.cylinder(SILVER,base,cap,.091,32,.044)
    g.ball(BRASS,cap+Z*.008,.096,26,12)
    for r,h,z,m in [(.316,.183,0.,wash(6)),(.167,.237,.176,SILVER),(.13,.072,.39,TRIM),(.112,.066,1.133,SILVER),(.079,.086,12.017,BRASS)]:
        g.cylinder(m,base+Z*z,base+Z*(z+h),r,26)
    g.cylinder(WARM,base-X*.102+Z*1.21,cap-X*.058-Z*.086,.005,7)
    for i in [0.,FH]:
        g.ring(SILVER,cap-Z*(.188+i),Z,.051,.008,15,6)
def fly(c,where,static=False):
    g=Mesh();staff(g)
    g.done('国旗台 / 校道边十二米旗杆',where,ORG,AZ)
    cols=83;rows=55
    u,v0=np.meshgrid(np.linspace(0.,1.,cols),np.linspace(0.,1.,rows))
    start=2.138+((c.start if c else 0)%120)/24
    g=Mesh();g.grid(fabric(),position(u,v0,start).reshape((rows,cols,3)).tolist(),sm=True,flip=True)
    g.uv=np.stack((u,v0),axis=2).reshape((-1,2)).tolist()
    flag=g.done('五星红旗 / 分幅缝线与风褶',where,point(PX,PY,ZT-.188),AZ)
    if static:return flag
    flag.shape_key_add(name='展幅')
    for f in range(-1,c.frames+4,2):
        k=flag.shape_key_add(name='风 / %03d'%f,from_mix=False)
        k.data.foreach_set('co',position(u,v0,start+(f-1)/24).ravel())
        for a,w in [(-2,0.),(0,1.),(2,0.)]:channel(k,'value',f+a,w)
    linear(flag.data.shape_keys)
    return flag
