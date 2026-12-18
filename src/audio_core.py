"""Small stereo desk and room responses for the film. All time arguments in seconds."""
from timeline import ROOT,TOTAL,FPS
from math import sin,cos,pi,exp,sqrt
import numpy as np
from scipy import signal
from fractions import Fraction
import soundfile as sf
SR=48000
END=TOTAL/FPS
OUTPUT=ROOT/'build'/'sound'
OUTPUT.mkdir(parents=True,exist_ok=True)
def sec(t):return int(round(SR*t))
def silent(dur=END):return np.zeros((sec(dur),2),dtype=np.float32)
def write(name,data,depth='PCM_24'):
    f=OUTPUT/(name+'.wav')
    f.parent.mkdir(parents=True,exist_ok=True)
    sf.write(f,data,SR,subtype=depth)
    print(f.name,len(data)/SR,'s /',round(20*np.log10(abs(data).max()+1e-9),2),'dBFS',flush=True)
def sine(t):return np.sin(t*2*pi)
def to_db(n):return 20*np.log10(np.maximum(n,1.e-9))
def gain(db):return 10.**(db/20.)
def rate(x,r):
    if abs(r-1)<.00001:return x.copy()
    f=Fraction(float(r)).limit_denominator(2400)
    return signal.resample_poly(x,f.numerator,f.denominator,axis=0).astype(np.float32)
def wav(path,position=0,duration=None):
    with sf.SoundFile(path) as inp:
        if position:inp.seek(round(position*inp.samplerate))
        x=inp.read(round(duration*inp.samplerate) if duration else -1,dtype='float32',always_2d=True)
        return rate(x,SR/inp.samplerate)
def fade(x,attack=.01,release=.08,pow=1):
    def ramp(a):return np.sin(np.linspace(0,pi/2,min(len(x),sec(a)),dtype=np.float32))**pow
    if attack:
        a=ramp(attack);x[:len(a)]*=a[:,None] if x.ndim==2 else a
    if release:
        a=ramp(release)[::-1];x[-len(a):]*=a[:,None] if x.ndim==2 else a
    return x
def filt(x,low=0,high=0,n=2):
    if low and high:sos=signal.butter(n,[low,high],btype='bandpass',fs=SR,output='sos')
    elif low:sos=signal.butter(n,low,btype='highpass',fs=SR,output='sos')
    elif high:sos=signal.butter(n,high,btype='lowpass',fs=SR,output='sos')
    else:return x
    return signal.sosfilt(sos,x,axis=0).astype(np.float32)
def db_peak(x,db=-4):
    return x*(gain(db)/max(np.max(np.abs(x)),1e-10))
def rms(x):
    return np.sqrt(np.mean(np.square(x))+1e-16)
def level(x,db,maximum=18):
    return x*min(gain(db)/rms(x),gain(db+maximum)/max(np.max(np.abs(x)),1e-9))
def spatial(x,pan=0,width=.89):
    if x.ndim==1 or x.shape[1]==1:
        x=x.ravel()
        return np.stack((x*sqrt(1.-pan),x*sqrt(1.+pan)),axis=1)
    mid=x.mean(1);side=(x[:,0]-x[:,1])*.5*width
    return np.stack(((mid+side)*sqrt(1.-pan),(mid-side)*sqrt(1.+pan)),axis=1)
def add(bus,time,x,vol=1,pan=None,width=1):
    i=sec(time)
    j=max(0,i)
    end=min(len(bus),i+len(x))
    if end<=j:return
    x=x[j-i:end-i]
    if pan is not None:x=spatial(x,pan,width)
    if x.ndim==1:x=x[:,None]
    bus[j:end]+=vol*x
def envelope(x,pairs,db=False):
    # Interpolate in modest blocks, so the full 4,320-frame edit fits laptop memory.
    t,amount=zip(*pairs)
    for j in range(0,len(x),SR*4):
        block=x[j:j+SR*4]
        curve=np.interp((j+np.arange(len(block)))/SR,t,amount)
        if db:curve=gain(curve)
        block*=curve[:,None] if x.ndim==2 else curve
    return x
def room(src,decay,pre=.015,colour=7100,seed=701,mode='wood',diffuse=.68):
    """Stereo responses. Discrete wall returns feed a decorrelated, damped late field."""
    rng=np.random.default_rng(seed)
    b=silent(decay*1.19+pre)
    t=np.arange(len(b))/SR-pre
    if mode=='vault':
        taps=[(.0041,.54,-.61),(.009,.53,.48),(.0147,.38,.19),(.022,.24,-.47),(.0318,.25,.56),(.0433,.207,-.6),(.0602,.153,.7),(.07833,.156,-.67),(.0971,.104,.15)]
    else:
        taps=[(.007,.42,-.52),(.0152,.35,.68),(.0295,.21,-.75),(.0476,.143,.85),(.061,.117,.14),(.097,.082,-.87)]
    for j in range(2):
        x=rng.normal(size=len(t)).astype(np.float32)
        x=filt(x,146,colour,2)*np.exp(-6.9*np.maximum(0,t)/decay)
        x*=np.minimum(1,np.maximum(0,t-.006)*63)
        x+=filt(rng.normal(size=len(t)),90,1320,2)*np.exp(-5.3*np.maximum(0,t)/decay)*np.clip((t-.049)*14,0,1)
        x=x/np.sqrt(np.sum(x*x))*diffuse
        for time,amp,angle in taps:x[sec(time+pre+.00037*angle*(1 if j else -1))]+=amp*sqrt(1+angle*(2*j-1))
        b[:,j]=filt(x,79,colour,1)
    out=np.zeros_like(src)
    for j in range(2):
        sample=src[:,j]*.69+src[:,1-j]*.31
        out[:,j]=signal.oaconvolve(sample,b[:,j])[:len(src)]
    return out
def field(name,start=0,duration=None):
    return wav(ROOT/'assets'/'field'/(name+'.flac'),start,duration)
def render_gain(bus,target=-20,peak=-1.85):
    import pyloudnorm as pyln
    meter=pyln.Meter(SR)
    n=meter.integrated_loudness(bus)
    bus*=gain(target-n)
    # Soft transition to an oversampled-safe ceiling above a generous dynamic range.
    ceiling=gain(peak);threshold=ceiling*.72
    for j in range(0,len(bus),SR*4):
        a=bus[j:j+SR*4]
        b=np.abs(a)
        a[:]=np.sign(a)*np.where(b<threshold,b,threshold+(ceiling-threshold)*np.tanh((b-threshold)/(ceiling-threshold)))
    print('Integrated loudness',round(meter.integrated_loudness(bus),2),'LUFS')
    return bus
