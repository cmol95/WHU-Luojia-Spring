"""Shore-facing halls. Recorded open-map footprints, estimated elevations.
Facade family informed by WHU's July 2021 published photographs of Hubin 13/14."""
from geo import *
import geoscene as site
KEYS=('r20205018','r8126469','w103947045','w103947049','w953298296','w103947044','w103947040','w1337114130','w306379145','w306379146','w358205740','w1491381731')
def build(where,n):
    r=random.Random(615563);g=Mesh();front=Mesh();trim=Mesh()
    on=n==52
    for key,x,y,z,H,levels,k,roof,far,evidence,pts,ends,faces in site.source('city')['buildings']:
        if key not in KEYS:continue
        # Balcony rhythm and services of the two court types differ from older slabs.
        new=key in KEYS[:2] or key in ('w953298296','w306379145')
        if key=='r20205018':z-=1.694;H-=1.37
        h=H/levels
        basecol=r.choice(['#b8b4ab','#beb9ae','#aead9f']) if new else r.choice(['#ac9c88','#988d80','#ac9582','#c2a790'])
        band=r.choice(['#ada992','#aca69b','#959b96'])
        vents=r.choice(['#4a504e','#383b39','#35474b'])
        rim=('#305e57',.361,.351) if new else '#8a664e'
        top='tiledark' if new else r.choice(['#7f8179','#766c5c','#73736b'])
        vs=[v(a,b,z+H) for a,b in pts]
        i0=g.points(vs)
        for tri in faces:g.f(top,[i0+j for j in tri])
        b=0
        for i1 in ends:
            for j in range(b,i1):
                p=vs[j]-Z*H;q=vs[j+1 if j+1<i1 else b]-Z*H
                t=(q-p);ln=t.length
                if ln<.11:continue
                t.normalize();v0=t.cross(Z);yaw=atan2(t.y,t.x)
                def kerb(mesh,m,a,offset,ht,width,dpth,ht0):
                    mesh.box(m,p+t*a+v0*offset+Z*ht,(width,dpth,ht0),yaw)
                g.face(basecol,[p-Z*.63,q-Z*.63,q+Z*H,p+Z*H])
                g.face('#726f67',[p-Z*12.21,q-Z*12.21,q-Z*.63,p-Z*.63])
                kerb(g,'cement',.5*ln,.081,H-.045,ln+.119,.342,.223)
                kerb(g,'granite',.5*ln,.151,H+.036,ln+.176,.471,.098)
                kerb(g,band,.5*ln,.154,.31,ln+.065,.273,.692)
                if ln<3:continue
                if new and ln>9 and b==0:
                    pt=p+v0*.42+Z*(H+.12);up=Z*1.373-v0*2.134
                    g.extrude(top,[pt,pt+t*ln,pt+t*ln+up,pt+up],-Z*.197)
                    kerb(g,'iron',.5*ln,-1.71,H+1.519,ln+.12,.157,.156)
                    for d in np.arange(.06,ln-.01,1.119):
                        trim.beam('#6c7977',pt+t*d+Z*.024,pt+t*d+Z*.024+up,.05,.058)
                if ln>18 and j%3==1:
                    kerb(g,'cement',.56*ln,-3.8,H+.83,4.07,3.24,1.63)
                    kerb(g,'base_stone',.56*ln,-3.81,H+1.668,4.53,3.68,.116)
                cnt=max(1,round((ln-.366)/(4.524 if new else 3.687)))
                bay=(ln-.366)/cnt
                for i in range(cnt):
                    x0=.183+bay*(i+.5)
                    deep=new and i%3!=1 and ln>10
                    w=bay*(.635 if deep else .557)
                    levelcol=r.choice(['#1c2f39','#4a5157','#475359','#213337','#37434a'])
                    if new:
                        kerb(g,'cement',x0-bay*.47,.176,H*.5,bay*.086,.389,H-.15)
                        if deep:
                            for sign in (-1,1):kerb(front,'bluestone',x0+sign*w*.516,.241,H*.493,.145,.412,H*.977)
                    for m in range(levels):
                        win=levelcol if r.random()>.25 else '#535853'
                        glow=on and r.random()<(.127 if new else .09)
                        if glow:win=('light',r.choice(['e7be83','ffd69b','fce3c2']),r.choice([.47,.854,1.183]))
                        z0=m*h
                        wid=w if deep else w*.916
                        ht=(.782 if deep else .582)*h
                        mid=z0+1.663
                        kerb(front,'iron',x0,.035,mid,wid+.105,.106,ht+.096)
                        kerb(front,win,x0,.112,mid,wid,.048,ht)
                        kerb(trim,'iron',x0+wid*.118,.152,mid,.055,.084,ht)
                        kerb(trim,'iron',x0,.152,mid+.276*ht,wid,.069,.043)
                        if new and deep:
                            kerb(front,vents,x0,.456,z0+.639,wid+.143,.122,.821)
                            kerb(trim,rim,x0,.426,z0+.162,wid+.278,.329,.156)
                            for j0 in range(5):
                                kerb(trim,'#6d7676',x0,.531,z0+.298+.147*j0,wid+.081,.061,.031)
                            kerb(trim,'#3b403d',x0,.531,z0+.606,.043,.101,.808)
                            kerb(trim,'steel',x0,.536,z0+1.087,wid+.127,.076,.046)
                            xx=x0+bay*.371
                            kerb(front,'iron',xx,.087,z0+1.694,.467,.182,1.229)
                            kerb(front,'#596665',xx,.202,z0+1.65,.372,.069,1.097)
                        else:
                            kerb(trim,band,x0,.14,mid-.325*h,wid+.187,.335,.101)
                            if r.random()<.627:
                                kerb(front,'#abaea5',x0-bay*.339,.305,z0+1.391,.694,.523,.521)
                                kerb(trim,'#748081',x0-bay*.339,.589,z0+1.391,.457,.067,.39)
                            if r.random()<.324:
                                kerb(trim,'#b2b89e',x0-.25*wid,.153,mid,.379*wid,.059,ht-.04)
            b=i1
    for model,name in [(g,'湖滨宿舍区 / 墙体与檐线'),(front,'格栅 / 窗洞与机位'),(trim,'竖梃与绿边')]:
        model.done(name,where)
