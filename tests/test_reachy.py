"""Pilot checks on Reachy Mini's control software in simulation. Start tests/start_reachy.sh first."""
import json,time,urllib.request as u
op=u.build_opener(u.ProxyHandler({}))
def call(m,p,b=None):
    r=u.Request('http://localhost:8000/api'+p,method=m,data=None if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'})
    with op.open(r,timeout=10) as x: return json.loads(x.read() or b'null')
yaw=lambda: call('GET','/state/present_body_yaw')
print('T1 data sharing on first start:',call('GET','/telemetry'))
print('T2 after turning it off:',call('PUT','/telemetry',{'enabled':False}), '| read back:',call('GET','/telemetry'))
time.sleep(6)
call('POST','/move/goto',{'body_yaw':0.0,'duration':1.0}); time.sleep(1.5)
a=yaw(); mv=call('POST','/move/goto',{'body_yaw':1.0,'duration':10.0}); time.sleep(3); b=yaw()
t=time.time(); s=call('POST','/move/stop',mv); dt=time.time()-t; c=yaw(); time.sleep(3); d=yaw()
print('T3 start',a,'| after 3 s',b,'| stop request took %.3f s'%dt,'| at stop',c,'| 3 s later',d,'|',s)
print('T3 moves still running:',call('GET','/move/running'))
print('T4 motors off:',call('POST','/motors/set_mode/disabled'),call('GET','/motors/status'))
print('T5 none of the requests above sent a password or sign-in token')
