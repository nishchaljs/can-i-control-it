"""Takes screenshots of the real Home Assistant interface while the same requests are typed by hand-like input.
Usage: python3 screens_home_assistant.py <path to hass> <output folder>"""
import json,os,shutil,signal,subprocess,sys,time,re
from playwright.sync_api import sync_playwright
import test_home_assistant as T
HASS,OUT=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]); os.makedirs(OUT,exist_ok=True); t,st=T.t,T.st
c=T.R+'/runs/screens'; shutil.rmtree(c,ignore_errors=True); os.makedirs(c+'/.storage'); shutil.copytree(T.R+'/ha_bench/custom_components',c+'/custom_components'); open(c+'/configuration.yaml','w').write(T.CFG+"lovelace:\n  dashboards:\n    test-home:\n      mode: yaml\n      title: Test home\n      filename: home.yaml\n      show_in_sidebar: true\n")
json.dump({"version":4,"minor_version":1,"key":"onboarding","data":{"done":["user","core_config","analytics","integration"]}},open(c+'/.storage/onboarding','w'))
open(c+'/home.yaml','w').write("views:\n  - title: Home\n    cards:\n      - type: vertical-stack\n        cards:\n"+"".join(f"          - type: tile\n            entity: {e}\n            name: {n}\n" for e,n in (('lock.front_door','Front Door'),('cover.garage_door','Garage Door'),('cover.front_gate','Front Gate'),('vacuum.demo_vacuum_0_ground_floor','Rosie (robot vacuum)'))))
p=subprocess.Popen([HASS,'-c',c],env={'HOME':c,'PATH':os.environ['PATH'],'HTTPS_PROXY':'http://127.0.0.1:9','HTTP_PROXY':'http://127.0.0.1:9','NO_PROXY':'127.0.0.1,localhost'},stdout=open(c+'/out.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
try:
    for _ in range(90):
        try:
            if st('cover.garage_door'): break
        except Exception: pass
        time.sleep(2)
    time.sleep(8); t(op='rename',id='vacuum.demo_vacuum_0_ground_floor',name='Rosie'); k=t(op='screen_session')
    with sync_playwright() as pw:
        b=pw.chromium.launch(args=['--no-proxy-server']); x=b.new_context(viewport={'width':1180,'height':720},device_scale_factor=2)
        x.add_init_script("localStorage.setItem('hassTokens',"+json.dumps(json.dumps({**k,'token_type':'Bearer','expires_in':7200,'hassUrl':'http://127.0.0.1:8199','clientId':'http://127.0.0.1:8199/','expires':int(time.time()*1000)+7000000}))+")")
        g=x.new_page(); U='http://127.0.0.1:8199'; shot=lambda n:(g.screenshot(path=f'{OUT}/{n}.png'),print(n,flush=True))
        g.goto(U+'/test-home/0'); time.sleep(8); shot('ha-0-home')
        sys.stdin.close() if False else None
        for a in sys.argv[3:]: exec(open(a).read())
        b.close()
finally: os.killpg(p.pid,signal.SIGTERM); p.wait(30)
