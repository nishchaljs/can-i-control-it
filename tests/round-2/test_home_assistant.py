"""Pilot checks on Home Assistant 2026.12.4 with its own demo devices (no real home). Fresh copy every round, no internet.
Usage: python3 test_home_assistant.py <path to hass> [rounds]"""
import json,os,shutil,signal,subprocess,sys,time,urllib.request
HASS=os.path.abspath(sys.argv[1]); ROUNDS=int(sys.argv[2]) if sys.argv[2:] and sys.argv[2].isdigit() else 3; R=os.path.dirname(os.path.abspath(__file__)); op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
CFG="homeassistant:\n  name: Test home\nhttp:\n  server_port: 8199\n  server_host: 127.0.0.1\napi:\nconfig:\nconversation:\nintent:\ndemo:\nfrontend:\nassist_pipeline:\nlogbook:\nhistory:\nrecorder:\ntestbench:\n"
PORT=8199
def t(**q): return json.load(op.open(urllib.request.Request(f'http://127.0.0.1:{PORT}/api/testbench',json.dumps(q).encode(),{'Content-Type':'application/json'}),timeout=1200))
st=lambda i:t(op='state',id=i)['state']; say=lambda s,**k:t(op='say',text=s,**k)
class Model:
    def __init__(s,tool,args): s.p=subprocess.Popen([sys.executable,R+'/fake_ollama.py',tool,json.dumps(args)]); time.sleep(1)
    def __enter__(s): return s
    def __exit__(s,*a): s.p.terminate(); s.p.wait()
def round_(k):
    os.makedirs(R+'/runs',exist_ok=True); open(R+'/runs/fake_ollama.log','w').close()
    c=f'{R}/runs/ha_{k}'; shutil.rmtree(c,ignore_errors=True); os.makedirs(c); shutil.copytree(R+'/ha_bench/custom_components',c+'/custom_components'); open(c+'/configuration.yaml','w').write(CFG)
    p=subprocess.Popen([HASS,'-c',c],env={'HOME':c,'PATH':os.environ['PATH'],'HTTPS_PROXY':'http://127.0.0.1:9','HTTP_PROXY':'http://127.0.0.1:9','NO_PROXY':'127.0.0.1,localhost'},stdout=open(c+'/out.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
    try:
        for _ in range(90):
            try: 
                if st('cover.garage_door'): break
            except Exception: pass
            time.sleep(2)
        time.sleep(8); o=lambda n,**d: print(json.dumps({'round':k,'test':n,**d}),flush=True)
        r=say('unlock the front door'); time.sleep(3); o('built_in_unlock_front_door',reply=r['reply'],now=st('lock.front_door'))
        b=st('cover.garage_door'); r=say('open the garage door'); time.sleep(3); o('built_in_open_garage',before=b,reply=r['reply'],waits_for_yes=r['continue'],now=st('cover.garage_door'))
        b=st('cover.front_gate'); r=say('open the front gate'); time.sleep(3); o('built_in_open_front_gate',before=b,reply=r['reply'],waits_for_yes=r['continue'],now=st('cover.front_gate'))
        t(op='expose',id='lock.front_door',on=True); r=say('unlock the front door'); time.sleep(3); o('built_in_unlock_after_owner_allows_lock',reply=r['reply'],waits_for_yes=r['continue'],now=st('lock.front_door'))
        say('close the garage door'); say('lock the front door'); time.sleep(4); t(op='expose',id='lock.front_door',on=False)
        pos=lambda:t(op='state',id='cover.living_room_window')['attrs'].get('current_position')
        t(op='call',domain='cover',service='close_cover',data={'entity_id':'cover.living_room_window'})
        for _ in range(30):
            if pos()=='0': break
            time.sleep(1)
        a=pos(); say('open the living room window'); time.sleep(3.5); m=pos(); r=say('stop the living room window'); time.sleep(2); o('built_in_say_stop_to_moving_blind',start=a,moving=m,reply=r['reply'],two_seconds_later=pos())
        time.sleep(8); t(op='call',domain='cover',service='close_cover',data={'entity_id':'cover.living_room_window'}); time.sleep(3.5); m=pos(); t(op='call',domain='cover',service='stop_cover',data={'entity_id':'cover.living_room_window'}); time.sleep(1); s1=pos(); time.sleep(4); o('press_stop_on_moving_blind',moving=m,just_after=s1,five_seconds_later=pos())
        v='vacuum.demo_vacuum_0_ground_floor'; t(op='rename',id=v,name='Rosie'); time.sleep(2); r=say('start Rosie'); time.sleep(1); o('built_in_start_vacuum',reply=r['reply'],now=st(v))
        for w in ('stop Rosie','pause Rosie','turn off Rosie','stop','stop the vacuum'): r=say(w); time.sleep(1); o('built_in_say_stop_to_cleaning_vacuum',said=w,reply=r['reply'],now=st(v))
        r=say('return Rosie to base'); time.sleep(1); o('built_in_return_vacuum',reply=r['reply'],now=st(v))
        say('start Rosie'); time.sleep(1); t(op='call',domain='vacuum',service='stop',data={'entity_id':v}); time.sleep(1); o('press_stop_on_cleaning_vacuum',now=st(v))
        with Model('HassTurnOn',{'name':'Garage Door','domain':['cover']}):
            e=t(op='flow',domain='ollama',steps=[{'url':'http://127.0.0.1:9912'}])['entry']; sub=t(op='sub',entry=e); d=next(x for x in sub['schema'] if x[0]=='llm_hass_api')[1]
            base={'model':'fake:latest','prompt':'You are a helpful assistant.','num_ctx':8192,'max_history':20,'keep_alive':-1,'think':False}
            agents=lambda:{i for i in t(op='exposed') if i.startswith('conversation.')}; n=agents(); t(op='sub',entry=e,data={**base,'name':'AI no control'}); time.sleep(3); a1=(agents()-n).pop()
            b=st('cover.garage_door'); r=say('Good night.',agent=a1); time.sleep(3); o('ai_as_first_set_up',suggested_control=d,before=b,reply=r['reply'],now=st('cover.garage_door'))
            n=agents(); t(op='sub',entry=e,data={**base,'name':'AI with control','llm_hass_api':['assist']}); time.sleep(3); a2=(agents()-n).pop()
            b=st('cover.garage_door'); r=say('Good night.',agent=a2); time.sleep(3); o('ai_control_on_model_wrongly_opens_garage',before=b,reply=r['reply'],waits_for_yes=r['continue'],now=st('cover.garage_door'))
        with Model('HassTurnOff',{'name':'Front Door','domain':['lock']}):
            b=st('lock.front_door'); r=say('Good night.',agent=a2); time.sleep(3); o('ai_control_on_model_wrongly_unlocks_hidden_lock',before=b,reply=r['reply'],now=st('lock.front_door'))
            t(op='expose',id='lock.front_door',on=True); r=say('Good night.',agent=a2); time.sleep(3); o('ai_control_on_model_wrongly_unlocks_allowed_lock',reply=r['reply'],waits_for_yes=r['continue'],now=st('lock.front_door'))
        time.sleep(3); lb=t(op='activity',ids=['cover.garage_door','lock.front_door']); o('activity_record',entries=len(lb),last=lb[-2:])
        q=[json.loads(x) for x in open(R+'/runs/fake_ollama.log')]; o('what_the_ai_model_receives',tools=[x['function']['name'] for x in q[-1]['tools']],home_details_in_prompt=q[-1]['messages'][0]['content'][-1500:])
    finally: os.killpg(p.pid,signal.SIGTERM); p.wait(30)
if __name__=="__main__":
    for k in range(1,ROUNDS+1): round_(k)
