import os,glob,json,time,ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
os.environ['HF_HUB_OFFLINE']='1'
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
P=open('orig/mv/asr.txt','a',encoding='utf8'); done=open('orig/mv/asr.txt',encoding='utf8').read()
for f in sorted(glob.glob('orig/mv/*.wav')):
    n=os.path.basename(f)[:-4]
    if '== '+n in done: continue
    t=time.time(); s,i=m.transcribe(f,language='ja',vad_filter=True,beam_size=3,temperature=0,max_new_tokens=120,condition_on_previous_text=False)
    R=[(round(x.start,2),round(x.end,2),x.text,round(x.no_speech_prob,2),round(x.avg_logprob,2)) for x in s]
    P.write('== %s %.1f초 (%d초 걸림)\n'%(n,i.duration,time.time()-t)+''.join('%.2f-%.2f [%.2f %.2f] %s\n'%(a,b,c,d,e) for a,b,e,c,d in R)); P.flush()
P.write('끝\n')
