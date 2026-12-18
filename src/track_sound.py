"""Quiet rubber surface and a sealed, half-full plastic bottle.
Contact onsets and perspectives come from the animated, deformed soles.
The first two quiet off-screen steps form a short J cut. Reflections are synthetic."""
from audio_core import *
from functools import lru_cache
import random,json,math
CUES=(3.765,4.519,5.287,6.043,6.849,7.611,8.304,9.104,9.808,10.495,11.174,11.916,12.607,14.068)
@lru_cache(maxsize=48)
def rubber(i,pitch):
    from foley import take
    # Reference peaks within the CC0 shoe take. Retain the slight brush
    # before the transient and shrink the tail, as the heel lifts.
    source=take('shoes')[:,0]
    p=sec(CUES[i])
    dry=source[p-sec(.039):p+sec(.22)]
    close=fade(rate(dry,1./pitch),.022,.123)
    return close,sec(.039/pitch)
def impact(dst,at,i,level,pan,distance,player,seed):
    rnd=random.Random(7194+seed)
    rng=np.random.default_rng(seed+325)
    pitch=round(rnd.uniform(1.106,1.187)*player,3)
    delay=min(.256,distance/343.4)
    base,peak=rubber(i,pitch)
    lp=max(1703,7763./(1.+.028*distance))
    dry=filt(base,84,lp)
    n=sec(.218);t=np.arange(n)/SR
    pulse=rng.normal(size=n)
    # A dull resonant contact and the small sound of the shoe rolling off.
    lo=filt(pulse,58.,193.*player,2)
    roll=.781*lo*np.exp(-t*31.)+.194*filt(pulse,242.,776.)*np.exp(-t*67.)
    roll+=.013*filt(pulse,918.,3671.)*np.exp(-((t-.144)/.029)**2)
    roll=fade(roll,.0023,.039)
    add(dst,at+delay-peak/SR,db_peak(dry,level),pan=pan)
    add(dst,at+delay-.002,db_peak(roll,level-2.08),pan=pan*.917)
    # Delayed concrete gallery return. No reverb on the lake bed.
    add(dst,at+delay-peak/SR+.082+.019*rnd.random(),db_peak(filt(dry,157,1678),level-17.45),pan=-.74*pan)
    return round(delay*SR)
def track(dst,document=None):
    path=ROOT/'reference/motion/track_steps.json'
    groups=json.loads(path.read_text('utf8'))
    rng=random.Random(4724)
    pitch={'小露':1.087,'阿清':.936,'江帆':.978,'阿北':1.042,'一林':.954,'泽':.916,'小文':1.123}
    hand={'小露':2,'阿清':6,'江帆':3,'阿北':10,'一林':12,'泽':4,'小文':8}
    for j,(q,d,p) in enumerate([(132.226,6.01,.508),(132.346,5.54,-.141)]):
        impact(dst,q,5+j,-32.4+3.51*j,p,d,1.022,112+j)
    for key,rows in groups.items():
        num=int(key[1:])
        for j,row in enumerate(rows):
            player=row['actor'];i=hand[player]
            hand[player]+=9
            d=row['range_m'];t=row['hit_sample']/SR;f=row['frame']
            # Keep the far shot on the other side of the field. Its quiet
            # delayed sound continues a fraction of a second beyond the cut.
            if num==39:
                vol=-16.85-16.*math.log10(d/3.16)-1.813*(row['lane']>=2)
                vol+=min(0.,(f-15)*.356)+min(0.,(63-f)*.523)
            elif num==40:vol=-46.618-16.*math.log10(d/86.)
            elif num==41:vol=-16.229-19.*math.log10(d/1.832)-.67*(row['lane']==1)
            else:vol=-32.818-21.*math.log10(d/10.139)
            vol+=rng.uniform(-1.18,1.22)
            shift=impact(dst,t,i%14,vol,row['pan'],d,pitch.get(player,1.),num*1000+j)
            if document is not None:document.append(dict(shot=key,source=player,frame=f,second=round(t,6),
                gain=round(vol,2),arrival_sample=row['hit_sample']+shift,pan=row['pan'],distance_m=d,foot=row['foot']))
    # At frame 19 the first of the five lobes touches. Air and water
    # settle independently at the same frequency used by the shape keys.
    from foley import clink
    clink(dst,139.742,-.374,-25.681,354)
    u=np.arange(sec(.893))/SR
    rng1=np.random.default_rng(44718)
    taps=rng1.normal(size=len(u))
    edge=fade((filt(taps,146,1165)*.514+sine(165.81*u+.46*sine(9.2*u))*.18)*np.exp(-u*36.7),.00068,.463)
    add(dst,139.751,db_peak(edge,-20.475),pan=-.343)
    ripple=filt(taps,234.,1034.)*np.exp(-u*4.17)*(.27+.73*np.square(sine(3.76*u-.072)))
    ripple+=filt(taps,1833.,4711.)*.219*np.exp(-u*6.6)*np.square(sine(3.76*u-.015))
    add(dst,139.774,db_peak(fade(ripple,.025,.113),-28.767),pan=-.33)
    # Fabric at the two wrists lifts at different times.
    for dx,pan,amp in [(.184,.476,-35.818),(.368,-.454,-36.817),(1.831,.494,-39.271)]:
        brush=rng1.normal(size=sec(.436))
        add(dst,141.5+dx,db_peak(fade(filt(brush,681,4776),.137,.293,1.74),amp),pan=pan)
