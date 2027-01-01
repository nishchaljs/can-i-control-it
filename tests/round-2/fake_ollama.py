"""A stand-in for an AI model (Ollama format). It always picks the wrong action given on the command line, as if it misheard.
Usage: python3 fake_ollama.py <tool ending> '<json arguments>'   (serves http://127.0.0.1:9912)"""
import json,os,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
T,A=sys.argv[1],json.loads(sys.argv[2])
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def out(s,o,t='application/json'):
        b=(json.dumps(o)+'\n').encode(); s.send_response(200); s.send_header('Content-Type',t); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_GET(s): s.out({'models':[{'name':'fake:latest','model':'fake:latest'}]})
    def do_POST(s):
        q=json.loads(s.rfile.read(int(s.headers.get('Content-Length',0))) or '{}')
        if not s.path.endswith('/chat'): return s.out({'capabilities':['tools'],'details':{},'model_info':{}})
        open(os.path.dirname(os.path.abspath(__file__))+'/runs/fake_ollama.log','a').write(json.dumps(q)+'\n')
        tools=[t['function']['name'] for t in q.get('tools') or []]; last=q['messages'][-1]
        pick=next((t for t in tools if t.endswith(T)),None)
        m={'role':'assistant','content':'Good night.'} if last['role']=='tool' or not pick else {'role':'assistant','content':'','tool_calls':[{'function':{'name':pick,'arguments':A}}]}
        s.out({'model':'fake:latest','created_at':'2027-01-01T00:00:00Z','message':m,'done':True,'done_reason':'stop'},'application/x-ndjson')
ThreadingHTTPServer(('127.0.0.1',9912),H).serve_forever()
