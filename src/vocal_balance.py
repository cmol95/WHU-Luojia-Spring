"""Rebalance supplied music against the diegetic track. Preserve stereo and
the original bed. The estimate only contributes the small difference signal.
All level curves use film time, in seconds. No pitching or time stretch."""
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
import hashlib,json,math
from audio_core import SR,sec,wav,gain,to_db,envelope,ROOT
# Main vocal fader above the old balance, with modest extra support in quiet phrases.
FRONT=[(0.,0.),(4.124,.0),(5.222,1.952),(8.8,2.474),(13.,2.126),(14.2,2.877),(22.414,2.806),
    (24.92,2.135),(27.6,1.904),(34.2,1.817),(44.0,2.371),(49.,1.877),(54.887,2.228),
    (57.931,2.854),(61.41,3.089),(65.38,2.976),(67.471,1.479),(70.82,1.837),(83.,2.155),
    (87.,2.427),(94.89,2.184),(100.,1.936),(109.51,2.112),(111.54,1.637),(112.68,1.423),
    (116.814,1.671),(118.73,2.044),(127.081,1.997),(132.531,2.154),(137.89,2.214),(145.,2.048),
    (150.,2.023),(155.,2.347),(157.5,2.506),(164.68,2.376),(169.84,2.163),
    (173.,1.654),(175.381,1.012),(176.70,0.)]
# Use only on the ambience/foley in places where syllables overlap with crowd or birds.
SPACE=[(0.,0.),(4.15,.0),(5.61,1.782),(12.,1.48),(14.147,3.562),(22.029,3.413),(24.61,1.344),
    (26.,.76),(38.,.92),(46.,.55),(49.,1.11),(55.,1.592),(58.,2.361),(63.,2.831),
    (65.96,2.23),(67.19,.62),(75.,.142),(85.,.31),(87.,1.197),(95.,1.63),(98.,.37),
    (108.,.05),(119.,.09),(126.,.47),(132.,.79),(139.,1.215),(143.,1.58),(145.,.61),
    (152.,.011),(157.,.137),(160.,.473),(167.,.187),(172.,.241),(175.,.011),(176.,.0)]
GROUP=960
def split(x,lo,hi):
    # A zero-phase band keeps the residual and the wanted audio aligned.
    filt=signal.butter(2,(lo,hi),output='sos',fs=SR,btype='bandpass')
    return signal.sosfiltfilt(filt,x,axis=0).astype('f')
def contour(x):
    z=np.mean(x.reshape((-1,GROUP,2))**2,axis=(1,2))
    return .02*(.5+np.arange(len(z))),10.*np.log10(np.maximum(z,1.e-14))
def ride(x,tc,db):
    for j in range(0,len(x),sec(4)):
        part=x[j:j+sec(4)]
        values=np.interp((j+np.arange(len(part)))/SR,tc,db)
        part*=gain(values[:,None])
def estimate(source,edits):
    stem=ROOT/'build/local-voice/estimate.wav'
    if not stem.exists() or not stem.with_suffix('.json').exists():raise ValueError('先按 docs/声音.md 生成本地估计轨')
    info=json.loads(stem.with_suffix('.json').read_text('utf8'))
    with stem.open('rb')as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=info['output_hash'] or hashlib.sha256(source.read_bytes()).hexdigest()!=info['source_hash']:
            raise ValueError('演唱估计轨与原对齐记录不符。')
    return edits(stem)
def rebalance(music,location,raw,record):
    v=estimate(raw,record)
    tc,db=contour(v)
    # Round the fast transitions of breaths and consonants. Quiet notes get up
    # to 0.8 dB of support without boosting gaps in the estimate.
    fast=maximum_filter1d(db,size=13,mode='nearest')
    active=gaussian_filter1d(np.clip((fast+53)/15.,0.,1.),5.)
    walk=gaussian_filter1d(np.clip((-24.-fast)/10.2,0.,.79),13.)
    up=active*(np.interp(tc,*zip(*FRONT))+walk)
    duck=active*np.interp(tc,*zip(*SPACE))
    add=split(v,90.,11130.)
    # Only the extra layer is slightly darker above the sibilant range.
    add-=split(v,6190.,12700.)*.292
    del v
    for j in range(0,len(add),sec(5)):
        part=add[j:j+sec(5)]
        u=np.interp((j+np.arange(len(part)))/SR,tc,up)
        part*=gain(u[:,None])-1.
    add[:sec(4.125)]=0.;add[sec(176.70):]=0.
    music+=add
    # In the full mix retain the stereo lake, low footfalls and stair reverb.
    # The broad, soft dip affects only the band that competes with consonants.
    mid=split(location,685.,5340.)
    location-=mid
    ride(mid,tc,-duck*.73)
    location+=mid
    ride(location,tc,-duck*.27)
    assert np.isfinite(music).all() and np.isfinite(location).all()
    return add,dict(singer=FRONT,space=SPACE,musical_source='build/local-voice/estimate.wav',
         estimate='HDemucs high, CPU, two overlapping offset passes',
         relative_vocal_rise_max_db=round(float(max(up)),2),location_cut_max_db=round(float(max(duck)),2))
