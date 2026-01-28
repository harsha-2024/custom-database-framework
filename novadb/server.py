import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from .sql import parse
from .engine import Engine

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path!='/query': self.send_response(404); self.end_headers(); return
        length=int(self.headers.get('content-length','0'))
        body=self.rfile.read(length)
        try:
            payload=json.loads(body or b'{}'); sql=payload.get('sql','')
            eng: Engine = self.server.engine
            rows=list(eng.execute(parse(sql)) or [])
            self.send_response(200); self.send_header('content-type','application/json'); self.end_headers()
            self.wfile.write(json.dumps({'rows':rows}).encode('utf-8'))
        except Exception as e:
            self.send_response(400); self.end_headers(); self.wfile.write(json.dumps({'error':str(e)}).encode('utf-8'))

def run(data_dir='./data', port=8080):
    srv=HTTPServer(('0.0.0.0',port), Handler); srv.engine=Engine(Path(data_dir))
    print(f'NovaDB server :{port}'); srv.serve_forever()

if __name__=='__main__': run()
