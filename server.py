import http.server
import socketserver
import os

from wifi_share_handler import FileHandler
from wifi_share_support import PORT, ensure_directories, print_startup_banner

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


if __name__ == "__main__":
    ensure_directories()
    print_startup_banner()

    with socketserver.TCPServer(("0.0.0.0", PORT), FileHandler) as httpd:
        print(f"Serving on port {PORT}")
        httpd.serve_forever()
