"""Leg swing, finger contact and weight transfer for the last three friends.
Offsets are in metres in the actor's own forward-facing coordinate system.
Re-test with pier_cast and the evaluated production rig via check_pier."""
from geo import *
def last(p):return p and p.get('shore_scene')==52
def prop(p,sign):return last(p) and p['shore']==0 and sign==1
def thorax(p,t,base,breathe):
    i=p['shore'];f=p['shore_frame']
    if not i:
        # Sit up out of a slouch with the left hand braced behind the hip.
        turn=-.112+.034*sin(.812*t)
        return rotz(turn)@Q(Y,.249+.009*sin(1.186*t))@Q(X,-.111+breathe+.015*cos(.826*t))
    if i==2:return rotz(.09+.029*cos(.6*t))@Q(X,.561+.043*sin(.972*t)+breathe)@Q(Y,-.057)
    return rotz(.016*sin(.62*t))@Q(X,.371-.19*smooth((f-8.)/48.)+.019*cos(1.04*t)+breathe)@Q(Y,.073)
def prop_target(p):return v(.319,.089,.4647+.07515)
def prop_orientation(j,align):
    o=j('palm.L')
    across=j('finger2-1.L')-j('finger5-1.L')
    forward=v(.541,-.841,0.)
    inward=v(-.841,-.541,.0)
    qc=align(j('finger3-1.L')-o,forward-Z*.571,across,inward+Z*.026)
    # A gentle fan. Finger pads bearing weight flatten from tip to base.
    dirs={}
    for i,(a,h) in enumerate([(.0,.0),(.96,.554),(.196,.243),(.0,.257),(-.153,.382),(-.391,.632)]):
        if not i:continue
        u=(forward+a*inward).normalized()
        if i==1:dirs[i]=[u-Z*.827,forward*.617+inward*.943-Z*.823,forward*.746+inward*.634-Z*.461]
        else:dirs[i]=[u-Z*h*1.311,u-Z*h*.814,u-Z*h*.26]
    return qc,dirs
def support(p,sign,t):
    i=p['shore']
    coeff={
        (2,-1):[7.645,-1.042,-.406,-.356,1.454],
        (2, 1):[2.728,-.426,-3.573,.291,1.19],
        (0, 1):[3.683,.473,-2.335,-.171,.403],
    }.get((i,sign))
    # Cyclic contact correction, measured in mm from every finger bone,
    # after subdivision. One term for each harmonic of the rocking legs.
    if i==0 and sign<0:coeff=[7.914,.577,2.915,.265,.638,.05,.073,.013,.013]
    if i==1 and sign>0:coeff=[-.523,.109,-2.098,-.02,.248,.002,-.019,-.001,.001]
    if i==1 and sign<0:coeff=[-2.68,.081,1.582,.022,.223,.003,.023,0.,.002]
    if coeff:
        a=(1.37+.265*i)*t
        return sum(q*s for q,s in zip(coeff,[1.]+[fn(j*a) for j in range(1,5) for fn in (sin,cos)]))*.001
    return 0.
