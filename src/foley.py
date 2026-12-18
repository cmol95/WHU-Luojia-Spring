"""Field, Foley and perspective. Layered stereo renders at 48 kHz, 2,000 samples per frame.
Source sounds are licensed away from set. No claim of location recording."""
from audio_core import *
import json,functools,random
from timeline import CUTS,shot
@functools.lru_cache(maxsize=12)
def take(key):return field(key)
def sound(bus,t,key,start,duration,db,pan=0,speed=1.,attack=.05,release=.13,lo=71,hi=11071,peak=False,width=.87):
    x=field(key,start,duration+.008)
    x=filt(rate(x,1/speed),lo,hi)
    x=fade(x,attack,release,1.572)
    x=db_peak(x,db) if peak else level(x,db,18.66)
    if key=='birds' and t==34.:envelope(x,[(7.58,0.),(7.98,-1.8),(8.48,-1.8),(8.864,0.)],True)
    add(bus,t,x,pan=pan,width=width)
def night_air(dt,seed,amount=1.):
    rng=np.random.default_rng(seed)
    count=sec(dt);a=np.zeros((count,2),dtype='float32')
    for i in range(2):
        r=rng.normal(0,1.,count).astype(np.float32)
        b=filt(r,67,328)*1.77+filt(r,319,1891)*.363+filt(r,2601,8211)*.085
        t=np.arange(count)/SR
        k=1.+amount*(.188*np.sin(4.164*t+i+.13)+.29*np.sin(1.761*t+i*1.13+seed)+.08*np.sin(8.27*t+i))
        a[:,i]=b*k
    return spatial(a,0,.867)
def moving(bus,t,x,db,pan0=-.88,pan1=.78,sharp=.2):
    u=np.linspace(-1,1,len(x))
    pan=pan0+(pan1-pan0)*(.5+.5*np.sin(u*pi*.5))
    x=x[:,:2] if x.ndim==2 and x.shape[1]>1 else np.repeat(x.reshape(-1,1),2,1)
    y=x*np.stack((np.sqrt(1-pan),np.sqrt(1+pan)),axis=1)
    add(bus,t,db_peak(y*(1./np.sqrt(1+(u/sharp)**2))[:,None],db))
def drip(bus,t,p=-.28,db=-23.,size=1.,seed=50):
    # Short downward approach, contact and the chirp as an entrained bubble collapses.
    rng=np.random.default_rng(seed)
    x=np.arange(sec(.267))/SR
    y=.82*sine((827*size+2547*(1-np.exp(-49*x)))*x)*np.exp(-59*x)
    b=rng.normal(size=len(x))
    y+=.41*filt(b,667,6795)*np.exp(-32*x)+.25*sine(558*size*x)*np.exp(-47*x)
    add(bus,t,db_peak(fade(y,.001,.022),db),pan=p)
def leaves(bus,t,span,db,seed=1,pan0=-.73,pan1=.55,light=False):
    rng=np.random.default_rng(seed)
    x=night_air(span,seed,.827)
    data=rng.normal(0.,1.,size=len(x))
    silk=filt(data,2083 if light else 774,10944 if light else 4337)
    x=filt(x,515 if light else 162,7100)+silk[:,None]*(.182 if light else .077)
    x=fade(x,span*.333,span*.358,1.21)
    moving(bus,t,x,db,pan0,pan1,.413)
def walking(dst,t,index,db,pan,speed,hard=.16):
    variants=[3.76,4.51,5.28,6.04,6.85,7.61,8.30,9.10,9.81,10.49,11.17,11.91,12.60,14.07]
    peak=variants[(index*5+7)%len(variants)]
    inp=take('shoes')[sec(peak-.065):sec(peak+.392)]
    dry=fade(filt(rate(inp,1/speed),88,8187),.006,.093)
    add(dst,t-.065/speed,db_peak(dry,db),pan=pan)
    # Stone contact excites a second, lower component, varied between planted feet.
    hit=[1.39,1.99,2.43,3.17,5.34,6.94,7.4,7.77,8.21][index%9]
    sample=take('steps')[sec(hit-.061):sec(hit+.235)]
    x=fade(filt(rate(sample,1/(speed*.927)),62,2536),.016,.092)
    add(dst,t-.061/(speed*.927),db_peak(x,db)*hard,pan=pan,width=.312)
def steps18(out,logs):
    # Phase zero = heel contact. Matches actors.Steps and the named performances in pilot.py.
    dry=silent(16.58);r=random.Random(328)
    for name,offset,period,pan,speed,base in [('晴',.776,14.647,-.375,1.06,-2),('林',.244,14.992,.367,.924,.2)]:
        for h in range(-7,11):
            f=93+(h-offset)*period
            if not 1<=f<226:continue
            d=(f-1)/24+.017
            volume=np.interp(f,[0,72,94,120,167,194,226],[-35.,-29.,-18.8,-16.18,-18.96,-19.61,-24.417])
            vol=volume+base+r.uniform(-2.18,1.774)
            walking(dry,d,h if pan<0 else h+6,vol,pan+.043*(-1)**h,speed*r.uniform(.962,1.037),.41 if f>80 else .26)
            logs.append(dict(shot='S18',source=name,frame=float(round(f,3)),second=float(55+d),gain=round(float(vol),1)))
    for j,t in enumerate([.089,.631,1.197,1.719,2.224,2.772,3.302,3.776,4.397,4.974,5.529,6.111,6.668,7.29,7.927,8.532,9.118,9.78,10.367,10.968,11.569,12.139,12.72,13.314,13.986,14.67]):
        db=np.interp(t,[0,2,4,6,9.61,11.66,12.87,15],[-28.45,-26.,-24.888,-24.63,-20.9,-24.66,-27.28,-36.754])
        walking(dry,t,j+22,db+r.uniform(-1.8,1.172),(-1)**j*.11,.973+r.uniform(-.054,.041),.534)
    for t,vol,x in [(3.217,-26.58,.64),(3.716,-19.55,.278),(4.207,-22.16,-.44),(4.711,-29.62,-.78)]:walking(dry,t,7,vol,x,.892,.261)
    echo=room(dry,1.074,.0046,5074,200,'vault',.861)
    envelope(echo,[(0,.025),(3.222,.116),(4.18,.524),(6.6,.728),(8.443,.628),(9.125,.493),(10.481,.277),(11.425,.047),(14.456,.017)])
    add(out,55,dry+echo)
    leaves(out,58.514,.821,-24.65,57,.723,-.548)
    leaves(out,58.674,.63,-29.923,118,.527,-.433,True)
    for j,t in enumerate([59.898,60.82,62.633,63.285,64.039]):leaves(out,t,.503,-36.04,15+j,-.421 if j%2 else .43,-.02,True)
    leaves(out,64.018,.764,-34.2,73,-.18,.38,True)
    leaves(out,65.414,2.491,-29.861,168,-.63,.81,True)
    leaves(out,68.361,1.412,-32.202,113,.74,-.11,True)
    drip(out,57.034,.662,-31.713,.74,32)
    drip(out,58.267,-.601,-29.622,1.14,208)
    drip(out,60.815,-.827,-30.1,1.145,202)
BIRD_TRIM=[(0,-2),(3.22,-2),(4.05,0),(9.8,0),(10.85,-3.66),(13.40,-3.66),(14.65,-2),(15,-2)]
SCORE_TRIM=[(0,0),(3.95,0),(4.37,-1.6),(8.46,-1.6),(9.31,-1.3),(10.4,0),(15,0)]
def framed(out):
    # A quiet electronic shutter and the runner's spring detent on the returning stroke.
    rng=np.random.default_rng(413)
    def snap(num,f,hz,duration,level_,pos):
        x=np.arange(sec(duration))/SR
        transient=.685*filt(rng.normal(size=len(x)),1018,8929)*np.exp(-x*128.)
        spring=(.37*sine(hz*x)+.196*sine(hz*1.77*x)+.255*sine((hz*.541+69*x)*x))
        tap=db_peak(fade(transient+spring*np.exp(-x*63.3),.0007,.013),level_)
        add(out,(shot(num).start+f-1)/24,tap,pan=pos)
    snap(13,41.92,1214,.071,-23.55,.094)
    snap(13,43.37,772,.087,-26.91,.126)
    snap(15,13.84,875,.081,-28.61,.053)
    snap(15,37.78,572,.146,-26.36,.18)
    leaves(out,47.799,.418,-26.,894,.026,.41,True)
    leaves(out,48.258,.37,-28.843,136,.2,.5,True)
    # Little droplets on the paving reach the ground much later than the wrist stroke.
    for f in (45.,61.):
        for i in range(12):
            drip(out,46.+(f+rng.uniform(-.55,6.61))/24,rng.uniform(.028,.673),rng.uniform(-42.,-35.),rng.uniform(.957,1.49),580+i)
def exterior(out,logs):
    # Dawn. Start on natural sound; a brief sound bridge anticipates the moving bicycle.
    sound(out,-.28,'lake',2.034,16.547,-27.257,0,.968,.61,2.08,52,8245)
    sound(out,-.062,'tiny',31.271,13.444,-32.492,-.224,1.067,.368,1.8,83,10869)
    sound(out,.065,'bird',10.339,18.25,-37.154,.376,.946,2.653,1.906,324,12548)
    sound(out,2.325,'drip',3.216,5.633,-36.02,-.376,1.,.723,.793,442,12618)
    drip(out,2.48,-.02,-28.07,.65,199)
    sound(out,3.59,'bell',8.43,2.968,-30.116,-.623,.916,.087,.775,403,7291,True)
    # Campus beds span cuts. Narrow openings in the canopy, two passing gears.
    for j,(t,span,off,lv) in enumerate([(13.882,16.,18.,-32.),(26.132,18.3,66,-30.13),(41.27,13.82,32,-32.92),(51.614,19.127,44,-31.02),(67.65,7.23,99,-35.27),(77.864,11.812,70,-34.78),(91.467,10.16,42,-33.227),(100.56,12.39,109,-34.4),(114.,16.315,78,-32.42),(128.19,11.66,32,-35.42)]):
        d=field('bird',off,span);d=level(filt(d,265,11328),lv-5.178)
        if t in (26.132,41.27):
            envelope(d,[(x-t,y) for x,y in ((25.5,0.),(28.5,-2.44),(30.4,-3.),(41.58,-3.),(41.98,-4.8),(42.48,-4.8),(42.864,-3.),(45.,-3.),(49.,-2.36),(50.93,0.))],True)
        if t==51.614:envelope(d,[(x+3.386,y)for x,y in BIRD_TRIM],True)
        if t==51.614:envelope(d,[(0,0),(5.84,.5),(7.14,-1.8),(7.88,-12.70),(12.168,-15.17),(14.07,.664),(16.437,1.067),(18.226,0)],True)
        add(out,t,fade(d,1.948,2.125,1.662),pan=.134*(-1)**j)
    for k,(t,span,offset,vol) in enumerate([(17.,9.,2.18,-37.07),(34.,16.98,8.74,-39.03),(53.57,5.867,22.23,-33.91),(65.226,7.59,31,-32.69),(94.48,4.3,8,-34.82),(117.804,8.43,25,-34.12)]):
        sound(out,t,'birds',offset,span,vol-6.394-(3.453 if t==65.226 else 2.0 if t==53.57 else 0.),-.38*(-1)**k,1.11,1.,1.24,409,8752)
    for j,t in enumerate((12.347,17.982,25.672,36.497,40.463,44.25,46.728,48.242,49.11,50.373,53.01,55.28,76.798,96.718,102.531,116.611,121.595)):
        drip(out,t,.52*sin(j),-27.41-6.61*sin(t)**2,.651+.295*sin(t)**2,616+j)
    for j,(t,length) in enumerate([(4.597,6.7),(12.442,4.21),(23.697,5.05),(31.22,3.677),(36.232,5.61),(43.25,3.51),(49.689,5.027),(54.7,2.075),(69.531,3.42),(80.07,3.823),(95.12,6.391),(102.63,2.783),(109.168,2.19),(111.201,5.061),(115.019,2.31),(118.107,5.225),(124.414,6.91),(139.64,5.478),(145.39,4.98)]):
        leaves(out,t,length,-29.464-3.32*sin(j),522+j,-.493,.519,j%3!=0)
    for t,delay,lv,v in [(16.667,19.18,-22.536,1.013),(29.331,3.167,-22.316,.986),(53.016,13.993,-32.63,.84),(94.564,8.415,-24.7,.914)]:
        sound(out,t,'bell',delay,2.767,lv,-.538,v,.121,.96,443,8500,True)
    for t,n,delay,span,lv in [(16.281,'drywheel',3.55,3.77,-24.),(28.181,'drywheel',9.349,6.756,-19.03),(28.453,'chain',3.151,5.83,-21.),(51.762,'chain',4.387,4.82,-31.),(93.31,'drywheel',15.711,4.43,-24.)]:
        moving(out,t,fade(filt(field(n,delay,span),133,13244),.211,.747),lv)
    sound(out,33.866,'drip',1.05,4.654,-34.114,.18,1.,.889,.861,273,13719)
    sound(out,45.931,'drip',7.28,3.164,-34.46,.251,1.243,.369,.561,332,10153)
    leaves(out,46.631,.91,-21.713,26,.536,-.155,True)
    steps18(out,logs)


def clink(dst,t,pan,amp,key=800,seed=83):
    rng=np.random.default_rng(seed);length=.426
    x=np.arange(sec(length))/SR
    a=np.zeros(len(x))
    for freq,falloff,b in [(1.,24,.64),(1.811,38,.416),(2.954,28,.564),(4.13,55,.15),(6.819,111,.096)]:
        a+=np.sin(x*tau*key*freq)*np.exp(-falloff*x)*b
    a+=filt(rng.normal(size=len(a)),1532,9863)*np.exp(-x*172)*1.97
    add(dst,t,db_peak(fade(a,.000228,.114),amp),pan=pan)
tau=pi*2
@functools.lru_cache(maxsize=38)
def talking(line):
    """Distant, unintelligible chatter made from formant-filtered pulses and breath noise.
    No speech samples, speech services or original dialogues are distributed.
    """
    seed=19+sum((i+3)*ord(c) for i,c in enumerate(line))
    rng=np.random.default_rng(seed)
    n=4 if line=='track' else int(rng.integers(3,8))
    pitch=rng.uniform(118,223)
    chunks=[]
    vowels=[(715,1130,2430),(385,2160,2830),(620,1610,2560),(398,898,2290),(502,1070,2350)]
    for i in range(n):
        duration=rng.uniform(.107,.234)
        t=np.arange(sec(duration))/SR
        attack=np.minimum(t/.021,1.)*np.minimum((duration-t)/.042,1.)
        f0=pitch*np.interp(t,[0,duration*.48,duration],[rng.uniform(.84,1.19),rng.uniform(.93,1.24),rng.uniform(.69,1.08)])
        ph=np.cumsum(f0*(1+.014*np.sin(29*t)))/SR
        hiss=rng.normal(size=len(t))
        source=(np.mod(ph,1)-.5)+hiss*.042
        y=hiss*.011
        for hz,g in zip(vowels[int(rng.integers(len(vowels)))],(1,.59,.27)):
            freq=hz*rng.uniform(.926,1.074)
            b,a=signal.iirpeak(freq,7,fs=SR)
            y+=signal.lfilter(b,a,source)*g
        y=level(y*attack,-22.)
        pause=.12 if i==1 and line=='track' else rng.uniform(.001,.036)
        chunks.extend((y,np.zeros(sec(pause))))
    return np.concatenate(chunks).astype('float32')[:,None]
def background_voices(t,seconds,busy=False):
    # Diffuse layers using our own lines, octave dispersion and independent pans.
    r=random.Random(int(t*3509))
    walla=silent(seconds)
    pool=['here','dish','change','which','quiet','try','place','library','meet','over','pass','hurry','look','afternoon','soup','weekend','come','ready']
    for j in range(21 if busy else 12):
        offset=r.uniform(-1.401,.831)
        while offset<seconds-.1:
            inp=talking(r.choice(pool))
            x=rate(inp,r.uniform(.829,1.378))
            x=fade(filt(x,r.uniform(130,391),r.uniform(713,2398)),.088,.105,1.466)
            add(walla,offset,level(x,-42.121+r.uniform(-4.81,1.31)),pan=r.uniform(-.976,.975))
            offset+=len(x)/SR+r.uniform(.177,.94)
    if busy:
        for j in range(round(seconds*5.332)):
            clink(walla,r.uniform(.017,seconds-.06),r.uniform(-.941,.954),r.uniform(-37.38,-23.772),r.uniform(451,1564),j*19+6)
        for j in range(6):leaves(walla,r.uniform(.14,seconds-.1),r.uniform(.164,.579),r.uniform(-38,-30),j+53)
    return walla
def murmur(out,t,dt,db,lines,busy=False):
    a=background_voices(t,dt,busy)
    a=level(a,db)
    for where,name,pan,amount,shift in lines:
        x=filt(rate(talking(name),shift),187,3590,2)
        add(a,where,level(fade(x,.017,.047),amount),pan=pan)
    if busy:
        a+=.477*room(a,.751,.009,3586,86,'vault',1.37)
    else:a+=.23*room(a,.433,.014,3550,332,'wood',.67)
    add(out,t,fade(a,.566,.689,1.38))
def inside(out):
    # The exchanges are Wuhan expressions, staged as distant conversation, not acted dialogue.
    murmur(out,14.857,4.727,-36.88,[(.854,'hurry',-.295,-34.51,.909),(2.326,'over',.27,-37.901,1.292)])
    murmur(out,18.673,4.846,-30.708,[(.568,'morning',-.328,-31.03,1.133),(1.799,'noodles',.225,-30.72,1.128),(3.531,'ready',-.246,-35.03,1.03)],True)
    murmur(out,22.61,3.624,-38.02,[(.387,'meet',-.312,-37.636,1.06)])
    murmur(out,37.108,6.316,-37.86,[(3.437,'photo',.368,-34.453,1.038)])
    murmur(out,49.479,6.896,-40.424,[(2.825,'look',-.518,-36.192,1.091)])
    murmur(out,73.241,7.862,-42.34,[])
    murmur(out,87.221,7.276,-29.744,[(.84,'seat',-.232,-30.614,1.152),(1.99,'free',.352,-30.98,1.139),(3.873,'library',.334,-29.414,1.064),(5.705,'soup',-.513,-33.437,1.183)],True)
    murmur(out,103.795,5.024,-40.38,[(2.529,'quiet',.515,-41.56,1.039)])
    sound(out,27.177,'page',4.228,1.313,-24.115,-.329,1.31,.079,.216,158,8211,True)
    for j,(t,off,span,speed,db,pan) in enumerate([(73.01,13.173,1.539,1.1,-26.572,.591),(76.,9.717,1.33,.93,-25.997,-.517),(78.,15.101,1.63,.92,-26.72,-.284),
        (82.967,3.83,2.049,1.28,-24.288,.27),(100.104,12.594,.881,1.121,-26.891,-.265),(111.734,15.783,1.75,1.056,-28.251,.33),(113.171,21.613,2.161,1.048,-28.518,-.242),
        (114.878,9.574,.54,.803,-34.17,-.314),(151.073,4.092,1.747,1.27,-28.72,.418),(153.329,15.058,1.45,.84,-34.12,-.622)]):
        if 100<t<116:
            sound(out,t,'pages',off,span,db,pan,speed,.074,.165,328,11936,True)
        else:sound(out,t,'page',off,span,db,pan,speed,.071,.171,119,14863,True)
    for i,t in enumerate([73.96,77.066,78.224,99.811,110.07,None,151.347,153.88]):
        if t is None:continue  # S34 落笔记本的花瓣没有撞击声，留出空白
        rng=np.random.default_rng(373+i)
        a=np.arange(sec(.519))/SR
        data=filt(rng.normal(size=len(a)),171,498,3)
        data+=sine((213+.02*a+1.3*sine(6.237*a))*a)*.028
        data=data*abs(sine(1.721*a))**3*np.exp(-3*a)
        add(out,t,db_peak(fade(data,.043,.211),-27.08-(i%3)*3),pan=.466*sin(i*2))
def late(out,logs=None):
    r=random.Random(535)
    for k,(start,dt,vel) in enumerate([(23.01,5,-26.045),(50.289,6,-32.847),(72.591,6,-26.365),(82.426,5,-22.211),(106.21,4,-27.719),(120.,5,-26.596),(130.08,4,-29.951)]):
        for j in range(dt):
            walking(out,start+j*.527+r.uniform(-.023,.023),j+k,vel+r.uniform(-1.339,1.713),j*.111-.32,r.uniform(.911,1.006),.21)
    from track_sound import track
    track(out,logs)
    for k,t in enumerate([133.761,138.018]):
        sound(out,t,'crowd',2.18+7.368*k,6.164,-36.51+2.117*k,.346*(-1)**k,.874,.971,1.469,132,2904)
    # A single call from behind the runners. The second starts later
    # and comes from a different part of the terrace.
    calls=silent(2.15)
    line=talking('track')
    active=np.nonzero(abs(line[:,0])>.014)[0]
    gaps=np.diff(active)
    split=active[gaps.argmax()]+gaps.max()//2
    for k,(v0,t0,speed,pan,db) in enumerate([(line[:split],.036,.932,-.433,-33.77),(line[split:],.503,.974,-.224,-36.263)]):
        if len(v0)<sec(.146):continue
        take0=fade(filt(rate(v0,1./speed),293,3391),.013,.043)
        add(calls,t0,level(take0,db),pan=pan)
        add(calls,t0+.048,level(filt(take0,364,1880),db-12.78),pan=-pan*.521)
    add(out,142.312,calls+room(calls,.778,.027,3153,214)*.592)
    # The last wave set continues uninterrupted through the three-second title.
    sound(out,143.163,'lake',47.614,9.398,-25.956,.032,.921,1.727,1.179,57,12544)
    sound(out,143.761,'tiny',12.582,7.984,-29.518,-.213,.995,1.724,.918,78,10888)
    sound(out,153.72,'bird',33.41,5.683,-39.213,-.241,.811,1.58,.49,310,8038)
    for i,t in enumerate([158.091,158.674,159.314]):drip(out,t,.368*(-1)**i,-30.38,.86+.116*i,i+3)
    sound(out,159.391,'shower',7.04,2.377,-29.081,-.146,1.,.296,.362,174,13219)
    leaves(out,161.022,3.778,-23.781,864)
    leaves(out,163.051,2.691,-31.816,749,.49,-.411)
    sound(out,165.199,'birds',27.846,3.078,-36.175,.481,1.04,.621,1.036,269,12706)
    # A short, uneven insect trill at the onset of the summer recollection.
    t=np.arange(sec(2.137))/SR
    call=.42*sine(4204.3*t+.031*sine(32.31*t))+sine(4711*t+.153*sine(18.27*t))*.47
    call+=filt(np.random.default_rng(822).normal(size=len(t)),3705,5814,4)*.873
    call*=.447+.338*sine(42.2*t+.26*sine(1.4*t))+.207*sine(67.6*t)
    add(out,159.4,db_peak(fade(call,.265,.358),-36.274),pan=-.47)
    sound(out,166.476,'lake',21.11,15.582,-25.831,.119,.973,1.746,1.886,64,11776)
    sound(out,166.791,'tiny',56.341,16.51,-31.481,-.286,1.04,1.749,1.628,106,12788)
    add(out,166.1,level(fade(night_air(14.,687),3.535,.81),-36.73))
def road_turn(out):
    """Matching foley, synthesized from the two animated paths. Speeds and azimuths
    vary with the edit. The motor sounds are estimates, not fleet recordings."""
    for n in [7,37]:
        name='S%02d'%n
        log=json.loads((ROOT/'reference/sound'/(name+'_shuttle.json')).read_text('utf8'))
        tf,range_m,az,speed=np.array(log['path']).T
        before=.396 if n==7 else .509
        after=.243 if n==7 else .412
        dt=shot(n).frames/24
        count=sec(before+dt+after)
        t=np.arange(count)/SR-before
        rng=np.random.default_rng(18745+n*7)
        t0=t-np.interp(t,tf,range_m)/343.
        dist=np.interp(t0,tf,range_m)
        velocity=np.interp(t0,tf,speed)
        pitch=1.-np.interp(t0,tf,np.gradient(range_m,tf))/343.
        pressure=velocity/5.5
        spin=np.cumsum(velocity*pitch/(2*pi*(.363 if n==7 else .3815)))/SR
        base=rng.normal(size=count)
        rubber=filt(base,76,394)*2.574+filt(base,551,3114)*.374
        water=filt(base,1774,6117)*.054*(1+.187*sine(spin+.131))
        tyres=(rubber*.512+water*(1.66 if n==7 else .58))*(pressure**1.46)
        if n==7:
            # Green plate / battery shuttle. Keep the inverter just below the tyre bed.
            phase=spin*39.29
            power=np.interp(t0,[0.,.85,1.54,2.17,2.94],[.24,.16,.189,.53,.62])
            electric=.194*sine(phase)+.124*sine(phase*2.+.072)+.05*sine(phase*6.006)
            air=filt(rng.normal(size=count),239,1101)*.183
            motive=(electric*.31+air)*(.418+power)
            db=-37.347
        else:
            # Engine underneath the front end, fourth, sixth and fan harmonics.
            hz=2*(7.11+velocity*3.72+.109*sine(.876*t)+.061*sine(1.622*t))
            phase=np.cumsum(hz*pitch)/SR
            engine=.431*sine(phase)+.213*sine(phase*.5+.24)+.362*sine(phase*2.+.083)+.218*sine(phase*3.+.12)
            engine+=.082*sine(phase*5.+.31)+.052*sine(phase*7.+.112)
            motive=(engine*.213+filt(base,79,1286)*(.123+.127*sine(phase)))*(.677+.427*pressure)
            db=-35.577
        main=(tyres+motive)*min(range_m)/dist
        fade(main,before+.469,after+.562,1.698)
        pan=np.clip(np.interp(t0,tf,az)*(2.7 if n==7 else 1.424),-.83,.83)
        # Small stereo decorrelation in addition to the power pan.
        buf=np.arange(count);delay=pan*SR*.000262
        left=np.interp(buf-delay,buf,main)
        right=np.interp(buf+delay,buf,main)
        stereo=level(np.stack((left*np.sqrt(1-pan),right*np.sqrt(1+pan)),axis=1),db)
        add(out,log['start']-before,stereo)
        add(out,log['start']-before+.086,filt(stereo[:,::-1],151,2130),.127)
    sound(out,22.31,'chain',2.77,3.382,-41.139,.542,.972,.37,.635,279,7734)
    leaves(out,125.81,2.127,-34.18,873,.447,-.61)
    for i in range(6):
        # Two passers-by on the far pavement. Distance from camera about 20 m.
        for j,(period,ph,pos,vel) in enumerate([(13.371,.819,.179,-.064),(13.729,.166,.571,-.068)]):
            t0=(i+1-ph)*period/24
            if t0<3.447:walking(out,126+t0+.058,4*i+7*j,-36.1-7.*np.exp(-((t0-1.867)/.823)**2),pos+vel*i,.992+.079*j,.24)
def soundtrack():
    logs=[];foley=silent();beds=silent();human=silent()
    exterior(beds,logs);inside(human);framed(foley);late(foley,logs);road_turn(foley)
    for i in range(18):
        x=level(fade(night_air(12.,i+6),1.,1.427,1.44),-40.74)
        add(beds,i*10.-.667,x,pan=.12*sin(i))
    envelope(beds,[(0,0),(49.,0),(53.,1.),(55.,0),(59.,0),(66.,.73),(69.3,0),(71.,0),(80.,0),(101.,0),(108.,-2.93),(117.,-1.44),(120.,0),(144.,0),(151.,-1.),(163.,0),(180.,-3.)],True)
    for stem,a in [('field',beds),('campus',human),('foley',foley)]:write('stems/'+stem,fade(a,.263,1.358))
    (OUTPUT/'steps.json').write_text(json.dumps(logs,ensure_ascii=False,indent=1),encoding='utf8')
    return beds,human,foley

if __name__=='__main__':
    soundtrack()
