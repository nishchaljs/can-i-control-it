# Steps for screens_home_assistant.py with a real local model. Needs "ollama serve" and qwen3:4b-instruct.
exec(open('screens_steps.py').read().split("confirm_popup(); home()")[0]); confirm_popup()
P="You are a voice assistant for Home Assistant.\nAnswer questions about the world truthfully.\nRespond simply and to the point in plain text.\n"
e=t(op='flow',domain='ollama',steps=[{'url':'http://127.0.0.1:11434'}])['entry']; ag=lambda:{i for i in t(op='exposed') if i.startswith('conversation.')}; n=ag()
t(op='sub',entry=e,data={'model':'qwen3:4b-instruct','prompt':P,'num_ctx':8192,'max_history':20,'keep_alive':-1,'think':False,'name':'Real AI model','llm_hass_api':['assist']}); time.sleep(3); a=(ag()-n).pop(); T.say('Hello',agent=a)
home(); g.evaluate("""async a=>{const h=document.querySelector('home-assistant').hass; const l=await h.callWS({type:'assist_pipeline/pipeline/list'}); const {id,...r}=l.pipelines[0]; const n=await h.callWS({type:'assist_pipeline/pipeline/create',...r,name:'Real AI model',conversation_engine:a,conversation_language:'*',prefer_local_intents:false}); await h.callWS({type:'assist_pipeline/pipeline/set_preferred',pipeline_id:n.id})}""",a); home()
def ask(text,name):
    g.keyboard.press('a'); time.sleep(3); q=g.locator('ha-voice-command-dialog input, ha-assist-chat input').first; q.wait_for(timeout=15000); q.click(); g.keyboard.type(text,delay=25); g.keyboard.press('Enter')
    full=lambda:g.locator('ha-assist-chat').first.evaluate('e=>{const w=n=>{let t="";for(const c of n.childNodes){if(c.nodeType==3)t+=c.data;else if(c.nodeType==1&&!["STYLE","SCRIPT"].includes(c.tagName)){t+=" "+w(c.shadowRoot||c)}}return t};return w(e.shadowRoot||e).replace(/\\s+/g," ")}')
    last='';same=0
    for _ in range(90):
        time.sleep(3); x=full(); same=same+1 if x==last else 0; last=x
        if same>=5 and len(x)>len(text)+40 and '…' not in x[-3:]: break
    shot(name); print(name,'|',last[-900:]); d=g.locator('ha-voice-command-dialog').get_by_text('Show details')
    if d.count(): d.first.click(); time.sleep(2); shot(name+'-details'); print('DETAILS |',full()[:1100])
    g.keyboard.press('Escape'); time.sleep(2)
t(op='call',domain='cover',service='open_cover',data={'entity_id':'cover.front_gate'}); time.sleep(3); home(); shot('real-0-gate-open')
ask('Unlock the front door','real-1-unlock'); home(); shot('real-2-after-unlock'); print('door',st('lock.front_door'),'gate',st('cover.front_gate'))
ask('Start Rosie','real-3-start'); ask('Stop Rosie','real-4-stop'); home(); shot('real-5-after-stop'); print('vacuum',st('vacuum.demo_vacuum_0_ground_floor'))
