import http.server
import socketserver
import os

PORT = 8080
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

class FileHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers['Content-Length'])
        filename = self.headers.get('X-Filename')

        if not filename:
            self.send_response(400)
            self.end_headers()
            return

        filepath = os.path.join(UPLOAD_DIR, filename)

        remaining = length
        with open(filepath, "wb") as f:
            while remaining > 0:
                chunk = self.rfile.read(min(4096, remaining))
                if not chunk:
                    break
                f.write(chunk)
                remaining -= len(chunk)

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

with socketserver.TCPServer(("0.0.0.0", PORT), FileHandler) as httpd:
    print(f"Serving on port {PORT}")
    httpd.serve_forever()
