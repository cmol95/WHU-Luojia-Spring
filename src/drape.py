"""Secondary tailoring. Small driven correctives in the garment's rest frame.
These preserve the actual weight-painted seams, work in a saved .blend, and have no
external cloth cache. No claim is made of a measured continuum cloth simulation.
"""
from geo import *
def flex(player,capture,frames):
    import actors
    spec=player.spec
    uniform=spec.uniform
    _,parts,labels=actors.fitted(spec,0)
    data,weights=next((m,w) for k,m,w in parts if k==uniform)
    coat=next(o for o in player.ob.children if o.data==data)
    if not data.color_attributes.get('Tint'):return
    scale=spec.stature/1.73
    xyz=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',xyz.ravel())
    col=np.empty((len(data.vertices),4),'f')
    data.color_attributes['Tint'].data.foreach_get('color',col.ravel())
    top=(np.linalg.norm(col[:,:3]-np.asarray(shade(spec.jacket))[None,:],axis=-1)<.04).astype(float)
    dx,dy,dz=(xyz/scale).T
    ax=np.abs(dx)
    hip=player.rest['thigh.L'][0].z/scale
    knee=player.rest['shin.L'][0].z/scale
    h=dz-hip
    def fade(a):
        r=np.clip(a,0.,1.)
        return r*r*(3-2*r)
    suit=uniform in ('male_casualsuit05','male_casualsuit02','male_casualsuit03')
    back=fade((dy-.026)/.057)
    waist=top*fade((.225-ax)/.054)*fade((.274-h)/.212)*fade((h+.153)/.082)
    tail=waist*(.194+.806*back)*fade((.16-h)/.147)
    arm=np.sum(weights[:,[i for i,k in enumerate(labels) if k.startswith(('arm.','fore.','palm.'))]],axis=1)
    waist*=1.-arm;tail*=1.-arm
    flag=1. if suit else .453
    # Longitudinal twist of the shirt or blazer hem as a thigh moves forwards.
    spin=np.stack((-.0048*tail*flag,.0121*tail*flag*np.clip(dx/.136,-1,1),
         .0086*flag*tail*np.sin(11.814*dx)+.00287*waist*np.sin(37.*dx+h*37)),axis=1)
    # Sleeve ends remain attached to the armature. Raise the cloth over the bent knee.
    billow=np.stack((.00223*waist*np.sin(36*dx-45*h),flag*(.009*tail+.0025*waist*np.cos(dx*24.2+55*h)),
          .0072*tail*flag+.00215*waist*np.sin(h*42.7+33*dx)),axis=1)
    def creases(sign):
        side=fade((sign*dx-.016)/.045)
        band=(1.-top)*side*np.exp(-((dz-knee)/.104)**2)
        ripple=np.sin(68*dz+dy*29+sign*dx*35)
        cuff=(1.-top)*side*np.exp(-((dz-.171)/.069)**2)
        return np.stack((sign*(.0024*band*ripple+.0012*cuff*np.sin(71.*dx-81*dz)),
              .00337*band*ripple+.00171*cuff*np.sin(81*dz-21*dy),
              -.00279*band*np.cos(53*dz-23*dx)+.0039*cuff),axis=1)
    def inputs(f):
        pose=player.history[f]
        j=lambda k:pose[k][0]
        lift=[];twist=[]
        for side in ('.L','.R'):
            d=j('thigh'+side)-j('shin'+side);k=j('shin'+side)-j('foot'+side)
            twist.append(d.y/d.length)
            lift.append(smooth((d.angle(k)-.119)/1.224))
        u=capture.solve[f][0]
        return [clamp((twist[0]-twist[1])*1.22,-1.,1.),.345+.284*sin(tau*u+.814)+.18*cos(2.47*u+capture.rhythm),*lift]
    curves=np.array([inputs(f) for f in frames])
    phases=curves.copy()
    # Lag on the loose hem, quicker response at the knee fold.
    for j in range(1,len(curves)):
        d=np.array([.374,.416,.653,.653])
        phases[j]=phases[j-1]+d*(curves[j]-phases[j-1])
    coat.data=mesh=data.copy()
    if uniform=='male_casualsuit05':
        # The middle of the split rear vent used to be carried almost completely
        # by the waist (0.94), while its neighbours were pulled by the thighs.
        # Re-weight the facing and outer layer together on this moving coat only.
        band=top*fade((dy-.064)/.046)*fade((.179-ax)/.086)*fade((.102-h)/.107)
        for i in np.flatnonzero((band>.0001)&(arm<.01)):
            m=band[i]
            u=fade((dx[i]+.077)/.154)
            v0=fade((h[i]+.073)/.186)
            waist0=.16+.458*v0
            leg=(.27+.223*fade(ax[i]/.124))*(1.-.87*v0)
            desired={'pelvis':1.-waist0-leg,'waist':waist0,'thigh.L':u*leg,'thigh.R':(1.-u)*leg}
            for j,n in enumerate(labels):
                if n not in desired and weights[i,j]<.00005:continue
                val=(1.-m)*weights[i,j]+m*desired.get(n,0.)
                coat.vertex_groups[n].add([int(i)],float(val),'REPLACE')
        part=band*np.cos(dx*43.1+11.2*h)
        xyz[:,1]+=scale*(.0036*part+.0046*band)
        xyz[:,2]-=scale*.0052*part*fade((.025-h)/.057)
        spin[:,1]+=.0096*band*np.tanh(dx*21.841)
        spin[:,2]-=.005*part
        billow[:,1]+=.0085*band+.0034*part
        billow[:,2]+=.005*band
        mesh.vertices.foreach_set('co',xyz.astype('f').ravel())
        coat['vent']='内外裁片按腰、髋与双腿平滑过渡'
    coat.shape_key_add(name='裁片',from_mix=False)
    for i,(title,offset) in enumerate([('衣角 / 扭转',spin),('下摆 / 松量',billow),('左膝 / 翻褶',creases(1)),('右膝 / 翻褶',creases(-1))]):
        key=coat.shape_key_add(name=title,from_mix=False)
        key.data.foreach_set('co',(xyz+scale*offset).astype('f').ravel())
        key.slider_min=-1
        for f,val in zip(frames,phases[:,i]):channel(key,'value',f,float(val))
    linear(mesh.shape_keys)
    coat['fabric']='随腿与转身的四条衣褶曲线'
