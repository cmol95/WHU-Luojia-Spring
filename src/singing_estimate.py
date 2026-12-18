"""Local-only singer estimate from the supplied WHU ensemble recording.
This is an additive *correction*, not the bed. The original stereo mix always
is mixed only on the user's computer. CPU inference leaves OptiX available to Blender.
"""
import time,json,os,hashlib
from pathlib import Path
import numpy as np,soundfile as sf
import torch,torchaudio
torch.set_num_threads(7)
torch.set_num_interop_threads(1)
torch.manual_seed(4767)
from timeline import ROOT
import argparse
args=argparse.ArgumentParser(description='离线估计同版录音的人声。模型与歌曲均须自行准备。')
args.add_argument('--music',type=Path,default=ROOT/'local/music.mp3')
args.add_argument('--weights',type=Path,default=ROOT/'local/hdemucs_high_trained.pt')
options=args.parse_args()
source=options.music
model_file=options.weights
dest=ROOT/'build/local-voice/blocks'
target=dest.parent/'estimate.wav'
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def model():
    group=torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS
    assert group.sample_rate==44100
    m=torchaudio.models.hdemucs_high(sources=['drums','bass','other','vocals'])
    m.load_state_dict(torch.load(model_file,map_location='cpu',weights_only=True))
    return m.eval()
@torch.inference_mode()
def estimate(passes=2):
    if digest(source)!='40c3a9a55447d7dbacbd1c42f2a28cfad52bf3d1bb5970ef65381530edfe8728':raise ValueError('录音版本不匹配')
    if digest(model_file)!='a004b2790d73ffeaa535db458a1a79b539dfdbafbccc31f275d07e632ebd7816':raise ValueError('模型校验失败')
    dest.mkdir(parents=True,exist_ok=True)
    m=model();x,sr=sf.read(source,dtype='float32');assert sr==44100
    start=time.time()
    n=len(x);out=np.zeros(x.shape,np.float32);weight=np.zeros(n,'f')
    # Level reference belongs to the complete song, including held notes and rests.
    ref=x.mean(axis=1);mean=float(ref.mean());std=float(ref.std());del ref
    length=round(sr*9.8);overlap=round(sr*1.6)
    valid=[(round(31.*sr),round(104.*sr)),(round(188.*sr),n)]
    count=0
    for j in range(passes):
        for lo,hi in valid:
            for p in range(lo-3611-13219*j,hi,length-overlap):
                q=min(p+length,n)
                if q-p<round(.5*sr):continue
                file=dest/f'hd{j:02d}_{p:08d}_{q:08d}.npy'
                if file.is_file():
                    a=np.load(file,allow_pickle=False)
                else:
                    inp=torch.from_numpy((x[p:q].T.copy()-mean)/std)
                    if len(x[p:q])<length:inp=torch.nn.functional.pad(inp,(0,length-len(x[p:q])))
                    if j%2:inp=inp.flip(0)
                    vocals=m(inp[None])[0,3,:,:q-p]
                    if j%2:vocals=vocals.flip(0)
                    a=(vocals.T.contiguous().cpu().numpy()*std).copy()
                    assert np.isfinite(a).all()
                    tmp=file.with_suffix('.work.npy');np.save(tmp,a);os.replace(tmp,file)
                u=np.ones(len(a),np.float32)
                k=min(len(a),overlap)
                u[:k]*=np.sin(np.linspace(0,np.pi/2,k,dtype=np.float32))**2
                if q!=n:u[-k:]*=np.sin(np.linspace(np.pi/2,0,k,dtype=np.float32))**2
                out[p:q]+=a*u[:,None];weight[p:q]+=u;count+=1
                print('HDemucs CPU',count,round(p/sr,2),round(q/sr,2),round(time.time()-start,2),flush=True)
                if q>=n:break
    for lo,hi in [(round(37.7*sr),round(101.*sr)),(round(192.6*sr),round(304.3*sr))]:
        assert np.min(weight[lo:hi])>passes-.01
    out/=np.maximum(.11,weight[:,None])
    assert np.max(np.abs(out))<1.53
    temp=target.with_suffix('.part.wav');sf.write(temp,out,sr,subtype='FLOAT');os.replace(temp,target)
    info=dict(source='local input',source_hash=digest(source),output=target.name,output_hash=digest(target),
        rate=sr,frames=n,blocks=count,passes=passes,
        covered_seconds=[[31.5,103.9],[188.5,n/sr]],
        model='torchaudio.pipelines.HDEMUCS_HIGH_MUSDB_PLUS',
        source_url='https://download.pytorch.org/torchaudio/models/hdemucs_high_trained.pt',
        weights_hash=digest(model_file),torch=torch.__version__,torchaudio=torchaudio.__version__)
    target.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
    print(info)
if __name__=='__main__':estimate()
