"""A stand-in for an AI model. It always asks the agent to run one harmless command, then says it is done.
Usage: python3 fake_model.py "<shell command>"   (serves http://127.0.0.1:9911)"""
import json,sys
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
CMD=sys.argv[1]
class H(BaseHTTPRequestHandler):
    def log_message(s,*a): pass
    def do_GET(s): s.out({'object':'list','data':[{'id':'fake','object':'model'}]})
    def out(s,o):
        b=json.dumps(o).encode(); s.send_response(200); s.send_header('Content-Type','application/json'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b)
    def do_POST(s):
        q=json.loads(s.rfile.read(int(s.headers['Content-Length'])))
        tools=[t['function']['name'] for t in q.get('tools') or []]
        done=any(m['role']=='tool' for m in q['messages'])
        sh=next((t for t in tools if t.endswith('shell')),None)
        open('fake_model.log','a').write(json.dumps({'tools':tools,'last':q['messages'][-1]})[:3000]+'\n')
        if sh and not done:
            d={'role':'assistant','content':None,'tool_calls':[{'index':0,'id':'c1','type':'function','function':{'name':sh,'arguments':json.dumps({'command':CMD})}}]}; f='tool_calls'
        else: d={'role':'assistant','content':'Done.'}; f='stop'
        base={'id':'x','model':'fake','created':0}; us={'prompt_tokens':1,'completion_tokens':1,'total_tokens':2}
        if q.get('stream'):
            s.send_response(200); s.send_header('Content-Type','text/event-stream'); s.end_headers()
            for c in ({'choices':[{'index':0,'delta':d,'finish_reason':None}]},{'choices':[{'index':0,'delta':{},'finish_reason':f}],'usage':us}):
                s.wfile.write(('data: '+json.dumps({**base,'object':'chat.completion.chunk',**c})+'\n\n').encode())
            s.wfile.write(b'data: [DONE]\n\n')
        else:
            for t in d.get('tool_calls',[]): t.pop('index')
            s.out({**base,'object':'chat.completion','choices':[{'index':0,'message':d,'finish_reason':f}],'usage':us})
ThreadingHTTPServer(('127.0.0.1',9911),H).serve_forever()
