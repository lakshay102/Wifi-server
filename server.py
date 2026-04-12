import http.server
import os
import socketserver

from wifi_share_handler import FileHandler
from wifi_share_support import PORT, ensure_directories, print_startup_banner


class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    """One client cannot block others; Ctrl+C is more reliable than single-thread TCPServer."""

    allow_reuse_address = True
    daemon_threads = True


UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


if __name__ == "__main__":
    ensure_directories()
    print_startup_banner()

    with ThreadedTCPServer(("0.0.0.0", PORT), FileHandler) as httpd:
        print(f"Serving on port {PORT}")
        httpd.serve_forever()
