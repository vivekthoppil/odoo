import sys, re, base64, time, threading, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
OUT = sys.argv[1]
NAMES = {9100: 'kitchen', 9101: 'bar'}
count = {}
class H(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Access-Control-Allow-Private-Network', 'true')
        self.send_header('Access-Control-Allow-Local-Network', 'true')
    def do_OPTIONS(self):
        self.send_response(204); self._cors(); self.end_headers()
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); body = self.rfile.read(n).decode('utf8', 'ignore')
        port = self.server.server_address[1]; name = NAMES[port]
        count[name] = count.get(name, 0) + 1
        stamp = time.strftime('%H%M%S')
        m = re.search(r'<image[^>]*width="(\d+)"[^>]*height="(\d+)"[^>]*>([^<]+)</image>', body)
        if m:
            w, h, data = int(m.group(1)), int(m.group(2)), base64.b64decode(m.group(3))
            bits = ''.join(f'{b:08b}' for b in data)[:w*h]
            img = Image.new('1', (w, h), 1)
            img.putdata([0 if c == '1' else 1 for c in bits])
            img.save(os.path.join(OUT, f'{name}_{count[name]:02d}_{stamp}.png'))
            kind = f'image {w}x{h}'
        else:
            kind = 'non-image job (e.g. cash drawer pulse)'
        with open(os.path.join(OUT, 'log.txt'), 'a') as f:
            f.write(f'{time.strftime("%H:%M:%S")} {name} job #{count[name]}: {kind}\n')
        self.send_response(200); self._cors(); self.send_header('Content-Type', 'text/xml'); self.end_headers()
        self.wfile.write(b'<?xml version="1.0"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"><s:Body><response success="true" code="" status="00000000" battery="0"/></s:Body></s:Envelope>')
    def log_message(self, *a): pass
for p in NAMES:
    threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', p), H).serve_forever, daemon=True).start()
print('fake printers up on 9100 (kitchen) and 9101 (bar)', flush=True)
while True: time.sleep(3600)
