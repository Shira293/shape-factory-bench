"""Launch a single local, human-playable instance of the same image-only interface."""
import argparse,json,threading,webbrowser
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import urlsplit
from engine import ROOT,LESSON
from session import Session

class Handler(BaseHTTPRequestHandler):
    def send_body(self,status,mime,data):
        self.send_response(status);self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
    def do_GET(self):
        files={'/':('index.html','text/html'),'/rules':('basics/rules.md' if LESSON else 'agent_rules.md','text/plain')}
        if self.path not in files:return self.send_error(404)
        name,mime=files[self.path];self.send_body(200,mime+'; charset=utf-8',(ROOT/name).read_bytes())
    def do_POST(self):
        if self.path!='/action':return self.send_error(404)
        origin=self.headers.get('Origin')
        if origin and origin!=self.server.origin:return self.send_error(403)
        if self.headers.get_content_type()!='application/json':return self.send_error(415)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 1<=n<=16384:raise ValueError()
            req=json.loads(self.rfile.read(n))
        except ValueError:return self.send_error(400)
        # The human console can start a new game after submitting.
        if req=={'op':'new'}:self.server.game=Session();req={'op':'observe'}
        ans=self.server.game.act(req)
        self.send_body(200,'application/json',json.dumps(ans).encode())
    def log_message(self,*args):pass

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=0);parser.add_argument('--no-browser',action='store_true')
    args=parser.parse_args()
    with HTTPServer(('127.0.0.1',args.port),Handler) as server:
        server.game=Session();server.origin=f'http://127.0.0.1:{server.server_port}'
        print(server.origin,flush=True)
        if not args.no_browser:threading.Timer(.3,webbrowser.open,args=(server.origin,)).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass
