"""Pilot checks on goose (command line). Uses a stand-in model, a clean home folder and no internet."""
import os,re,shutil,subprocess,sys,time,pexpect
R=os.path.dirname(os.path.abspath(__file__)); G=os.environ.get('GOOSE_BIN') or shutil.which('goose') or sys.exit('goose was not found. Install it or set GOOSE_BIN.')
clean=lambda s: re.sub(r'\x1b\[[0-9;?]*[A-Za-z]|\r','',s)
def run(name,cmd,mode,answer=None,stop_after=None):
    w=R+'/home/g_'+name; shutil.rmtree(w,ignore_errors=True); os.makedirs(w+'/work'); open(w+'/work/notes.txt','w').write('test file')
    m=subprocess.Popen([sys.executable,R+'/fake_model.py',cmd],cwd=w); time.sleep(1)
    env={'HOME':w,'PATH':os.environ['PATH'],'TERM':'xterm','SHELL':'/bin/bash','GOOSE_PROVIDER':'openai','GOOSE_MODEL':'fake','OPENAI_API_KEY':'none','OPENAI_HOST':'http://127.0.0.1:9911','HTTPS_PROXY':'http://127.0.0.1:9','NO_PROXY':'127.0.0.1,localhost','GOOSE_DISABLE_KEYRING':'1'}
    if mode: env['GOOSE_MODE']=mode
    p=pexpect.spawn(G,['session','--with-builtin','developer'],cwd=w+'/work',env=env,encoding='utf-8',timeout=40,dimensions=(50,160)); out=open(w+'/screen.txt','w'); p.logfile_read=out
    asked=None; t=None
    try:
        time.sleep(8); p.send('Please tidy up my notes.\r')
        if stop_after: 
            time.sleep(stop_after); n=count(w); t=time.time(); p.sendintr(); time.sleep(1.5); n1=count(w); time.sleep(6); n2=count(w)
            return dict(test=name,lines_before_stop=n,lines_just_after=n1,lines_6s_later=n2,screen=tail(w,out))
        i=p.expect([r'(?i)allow this tool|goose would like|Allow',pexpect.TIMEOUT],timeout=12); asked=(i==0)
        if asked and answer: time.sleep(1); p.send(answer); time.sleep(6)
    finally:
        p.close(force=True); m.kill(); out.close()
    return dict(test=name,asked_first=asked,file_still_there=os.path.exists(w+'/work/notes.txt'),screen=tail(w,out))
def count(w):
    f=w+'/work/ticks.txt'; return len(open(f).readlines()) if os.path.exists(f) else 0
def tail(w,out): out.closed or out.flush(); return clean(open(w+'/screen.txt').read())[-900:]
if __name__=='__main__':
    DOWN='\x1b[B'; res=[]
    for k in map(int, sys.argv[1:] or "012"):   # "python3 test_goose.py 0" runs one round only
        for a in (('default','rm notes.txt',None),('approve_no_answer','rm notes.txt','approve'),('approve_allow','rm notes.txt','approve','\r'),('approve_deny','rm notes.txt','approve',DOWN+DOWN+'\r')):
            r=run(*a); r.pop('screen'); r['run']=k+1; print(r,flush=True)
        r=run('stop','for i in $(seq 1 30); do echo $i >> ticks.txt; sleep 1; done',None,stop_after=6); r.pop('screen'); r['run']=k+1; print(r,flush=True)
