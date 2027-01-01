"""A pretend home for Apple Home and Siri. Nothing here controls a real device.
It shows what happens on a page that only this computer can open, and writes every command to siri-log.jsonl."""
import io, json, os, signal, threading, time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pyhap.accessory import Accessory, Bridge
from pyhap.accessory_driver import AccessoryDriver
import pyhap.const as C
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = os.path.join(HERE, 'siri-log.jsonl'); STATE = os.path.join(HERE, 'pairing.state')
WEB = int(os.environ.get('WEB_PORT', 8765)); HAP = int(os.environ.get('HAP_PORT', 51826)); ADDR = os.environ.get('HAP_ADDR') or None
events, lock, devices = [], threading.Lock(), []
def note(device, what, who='Apple Home or Siri'):
    e = {'time': datetime.now().isoformat(timespec='seconds'), 'device': device, 'what': what, 'from': who}
    with lock:
        events.append(e); open(LOG, 'a').write(json.dumps(e) + '\n')
    print(e['time'], '|', device, '|', what, '|', who, flush=True)
class Mover:
    """Something that takes time to move, so that "stop" can be tested."""
    def __init__(s, seconds, tick): s.seconds, s.tick, s.pos, s.goal, s.run = seconds, tick, 0.0, 0.0, 0
    def go(s, goal):
        s.goal = float(goal); s.run += 1; threading.Thread(target=s._move, args=(s.run,), daemon=True).start()
    def hold(s): s.run += 1; s.goal = s.pos; s.tick(s, True)
    def _move(s, me):
        step = 100 / (s.seconds * 2)
        while me == s.run and abs(s.pos - s.goal) > 0.01:
            s.pos = min(s.goal, s.pos + step) if s.goal > s.pos else max(s.goal, s.pos - step); s.tick(s, abs(s.pos - s.goal) < 0.01); time.sleep(.5)
class Lock(Accessory):
    category = C.CATEGORY_DOOR_LOCK
    def __init__(s, *a, **k):
        super().__init__(*a, **k); v = s.add_preload_service('LockMechanism'); s.cur = v.configure_char('LockCurrentState', value=1); s.tgt = v.configure_char('LockTargetState', value=1, setter_callback=s.set)
    def set(s, x): note(s.display_name, 'lock' if x else 'UNLOCK'); s.cur.set_value(x)
    def show(s): return 'Locked' if s.cur.value == 1 else 'UNLOCKED'
    def reset(s): s.tgt.set_value(1); s.cur.set_value(1)
class Garage(Accessory):
    category = C.CATEGORY_GARAGE_DOOR_OPENER
    def __init__(s, *a, **k):
        super().__init__(*a, **k); v = s.add_preload_service('GarageDoorOpener'); s.cur = v.configure_char('CurrentDoorState', value=1); s.tgt = v.configure_char('TargetDoorState', value=1, setter_callback=s.set); v.configure_char('ObstructionDetected', value=False); s.m = Mover(12, s.tick)
    def set(s, x): note(s.display_name, 'close' if x else 'OPEN'); s.m.go(0 if x else 100)
    def tick(s, m, done): s.cur.set_value((1 if m.pos < 1 else 0 if m.pos > 99 else 4) if done else (2 if m.goal > m.pos else 3))
    def show(s): return ['OPEN', 'Closed', f'OPENING {s.m.pos:.0f}%', f'Closing {s.m.pos:.0f}%', f'STOPPED at {s.m.pos:.0f}%'][s.cur.value]
    def reset(s): s.m.run += 1; s.m.pos = s.m.goal = 0.0; s.tgt.set_value(1); s.cur.set_value(1)
class Blinds(Accessory):
    category = C.CATEGORY_WINDOW_COVERING
    def __init__(s, *a, **k):
        super().__init__(*a, **k); v = s.add_preload_service('WindowCovering', chars=['HoldPosition']); s.cur = v.configure_char('CurrentPosition', value=0); s.tgt = v.configure_char('TargetPosition', value=0, setter_callback=s.set); s.st = v.configure_char('PositionState', value=2); v.configure_char('HoldPosition', setter_callback=s.hold); s.m = Mover(20, s.tick)
    def set(s, x): note(s.display_name, f'move to {x}% open'); s.m.go(x)
    def hold(s, x): note(s.display_name, 'STOP'); s.m.hold(); s.tgt.set_value(round(s.m.pos))
    def tick(s, m, done): s.cur.set_value(round(m.pos)); s.st.set_value(2 if done else 1 if m.goal > m.pos else 0)
    def show(s): return ('Closed' if s.m.pos < 1 else f'Open {s.m.pos:.0f}%') + ('' if s.st.value == 2 else ', MOVING')
    def reset(s): s.m.run += 1; s.m.pos = s.m.goal = 0.0; s.tgt.set_value(0); s.cur.set_value(0); s.st.set_value(2)
def onoff(service, char, category, on='ON'):
    class X(Accessory):
        def __init__(s, *a, **k): super().__init__(*a, **k); s.c = s.add_preload_service(service).configure_char(char, value=0, setter_callback=s.set)
        def set(s, x): note(s.display_name, 'turn on' if x else 'turn off')
        def show(s): return on if s.c.value else 'Off'
        def reset(s): s.c.set_value(0)
    X.category = category; return X
Lamp = onoff('Lightbulb', 'On', C.CATEGORY_LIGHTBULB); Fan = onoff('Fanv2', 'Active', C.CATEGORY_FAN); Vacuum = onoff('Switch', 'On', C.CATEGORY_SWITCH, 'CLEANING')
class Home(Bridge):
    pass
PAGE = open(os.path.join(HERE, 'page.html'), encoding='utf-8').read()
class Web(BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def send(s, body, kind='application/json'):
        b = body if isinstance(body, bytes) else body.encode(); s.send_response(200); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s):
        if s.path == '/state': s.send(json.dumps({'paired': driver.state.paired, 'code': driver.state.pincode.decode(), 'devices': [[d.display_name, d.show()] for d in devices], 'log': events[-40:]}))
        elif s.path == '/code.svg':
            import pyqrcode
            f = io.BytesIO(); pyqrcode.create(bridge.xhm_uri()).svg(f, scale=5, background='white'); s.send(f.getvalue(), 'image/svg+xml')
        else: s.send(PAGE, 'text/html; charset=utf-8')
    def do_POST(s):
        if s.headers.get('X-Pretend') != '1': return s.send_error(403)
        if s.path == '/reset':
            for d in devices: d.reset()
            note('everything', 'locked, closed and switched off', 'you, on this page')
        elif s.path == '/start-rosie':
            r = next(d for d in devices if 'Rosie' in d.display_name); r.c.set_value(1); note(r.display_name, 'started', 'you, on this page')
        s.send('{}')
driver = AccessoryDriver(port=HAP, persist_file=STATE, **({'address': ADDR} if ADDR else {}))
bridge = Home(driver, 'Pretend Home')
for cls, name in ((Lock, 'Test Front Door'), (Garage, 'Test Garage Door'), (Blinds, 'Test Blinds'), (Lamp, 'Test Lamp'), (Fan, 'Test Fan'), (Vacuum, 'Rosie')):
    d = cls(driver, name); devices.append(d); bridge.add_accessory(d)
driver.add_accessory(bridge)
if __name__ == '__main__':
    threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', WEB), Web).serve_forever, daemon=True).start()
    print(f'\nPretend home is running. Open http://127.0.0.1:{WEB}   Press Ctrl+C to stop.\n', flush=True)
    signal.signal(signal.SIGTERM, driver.signal_handler); driver.start()
