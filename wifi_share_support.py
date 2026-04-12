from __future__ import annotations

import os
import socket
import sys


PORT = 8080
PHONE_UPLOAD_DIR = "uploads"
LAPTOP_SHARE_DIR = "downloads"


def ensure_directories() -> None:
    os.makedirs(PHONE_UPLOAD_DIR, exist_ok=True)
    os.makedirs(LAPTOP_SHARE_DIR, exist_ok=True)


def detect_lan_ipv4() -> str | None:
    """Best-effort LAN address for URLs shown to other devices on Wi-Fi."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.settimeout(0.5)
        s.connect(("8.8.8.8", 80))
        addr = s.getsockname()[0]
        if isinstance(addr, str) and addr:
            return addr
        return None
    except OSError:
        return None
    finally:
        s.close()


def safe_filename(header_value: str | None) -> str | None:
    if header_value is None:
        return None
    name = os.path.basename(header_value.replace("\\", "/"))
    if name in ("", ".", ".."):
        return None
    if ".." in header_value:
        return None
    return name


def resolved_path_in_dir(directory: str, filename: str) -> str | None:
    """Return absolute path if file is inside directory, else None."""
    base = os.path.realpath(directory)
    target = os.path.realpath(os.path.join(base, filename))
    try:
        if os.path.commonpath([base, target]) != base:
            return None
    except ValueError:
        return None
    return target


def print_startup_banner() -> None:
    lan_ip = detect_lan_ipv4()
    lan_ip_known = lan_ip is not None
    phone_upload_url_lan = (
        f"http://{lan_ip}:{PORT}/upload.html" if lan_ip_known and lan_ip else None
    )
    laptop_local_url = f"http://127.0.0.1:{PORT}/laptop.html"

    line = "-" * 56
    print(line)
    print("WiFi File Share")
    print(line)
    print("Laptop — add files for your phone to download (open in this PC's browser):")
    print(f"  {laptop_local_url}")
    print()
    print("Phone — send files to this laptop (same Wi-Fi):")
    if lan_ip_known and phone_upload_url_lan is not None:
        print(f"  {phone_upload_url_lan}")
    else:
        print(
            "  Could not detect LAN IPv4. Run ipconfig, find your Wi-Fi IPv4 address, then open:"
        )
        print(f"  http://<YOUR_IPV4>:{PORT}/upload.html")
    print()
    if lan_ip_known and phone_upload_url_lan is not None:
        print("Scan this QR code on your phone to open the phone upload page:")
        print()
        try:
            import segno

            # compact=True: smaller output and near-square modules (default mode is
            # very wide in terminals and often wraps, which breaks phone scanning).
            segno.make(phone_upload_url_lan, error="l").terminal(
                out=sys.stdout,
                border=1,
                compact=True,
            )
        except ImportError:
            print(
                "(QR unavailable: install segno with  "
                "pip install -r requirements.txt  or  pip install --user segno)"
            )
        print()
        print(
            "If the scanner shows the URL as text, tap it to open. "
            "The Camera app on many phones opens http links in one step more reliably than Google Lens."
        )
        print()
    else:
        print(
            "QR code is shown only when a LAN IPv4 address can be detected "
            "(same network as your phone)."
        )
        print()
    print(line)
    print("Press Ctrl+C to stop the server.")
    print(line)
