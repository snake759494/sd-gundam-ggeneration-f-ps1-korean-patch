# 동영상 추출: mv.py sheet|wav 디스크 이름…  (ffmpeg psxstr 디코더)
import sys,os,subprocess;sys.path.insert(0,'scripts')
import imageio_ffmpeg
from iso import Disc
FF=imageio_ffmpeg.get_ffmpeg_exe(); SRC='../SD Gundam - GGeneration-F (Japan) (Disc %d) (Track 1).bin'
def raw(d,n,out):
    D=Disc(SRC%d); l,s=D.files['MOVIE/'+n]; k=(s+2047)//2048
    with open(out,'wb') as f:
        for i in range(0,k,2000): f.write(D.raw(l+i,min(2000,k-i)))
ALL={1:'GFS GG3MV00 GG3MV01 GG3MV02 GG3MV04 GG3MV15 GG3MV19 GG3MV20 GG3MV23 GG3MV24 GG3MV30 GG3MV31 GG3MV32',2:'GG3MV05 GG3MV06 GG3MV07 GG3MV08 GG3MV10 GG3MV11 GG3MV12 GG3MV14 GG3MV25 GG3MV26 GG3MV34',3:'GG3MV03 GG3MV09 GG3MV13 GG3MV16 GG3MV17 GG3MV18 GG3MV21 GG3MV22 GG3MV27 GG3MV28 GG3MV29 GG3MV35'}
def one(x):
    d,n=x; t='orig/mv/'+n; raw(d,n+'.STR',t+'.str')
    r=subprocess.run([FF,'-y','-loglevel','error','-f','psxstr','-i',t+'.str','-vn','-ac','1','-ar','16000',t+'.wav','-an','-vf','fps=1/3,scale=160:-1,tile=8x5','-frames:v','1',t+'.png'],capture_output=True,text=True)
    q=subprocess.run([FF,'-f','psxstr','-i',t+'.str'],capture_output=True,text=True).stderr
    return n,[l.strip() for l in q.split('\n') if 'Stream' in l or 'Duration' in l],r.stderr[:200]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as p:
        for r in p.map(one,[(d,n) for d in ALL for n in ALL[d].split()]): print(*r)
