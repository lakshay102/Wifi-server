from __future__ import annotations

import http.server
import json
import mimetypes
import os
import urllib.parse
from typing import BinaryIO

from wifi_share_support import (
    LAPTOP_SHARE_DIR,
    PHONE_UPLOAD_DIR,
    resolved_path_in_dir,
    safe_filename,
)


class FileHandler(http.server.SimpleHTTPRequestHandler):
    def _discard_body(self, length: int) -> None:
        remaining = length
        while remaining > 0:
            chunk = self.rfile.read(min(65536, remaining))
            if not chunk:
                break
            remaining -= len(chunk)

    def _read_content_length(self) -> int | None:
        raw = self.headers.get("Content-Length")
        if raw is None:
            return None
        try:
            return int(raw)
        except ValueError:
            return None

    def _stream_body_to_file(self, filepath: str, length: int) -> None:
        remaining = length
        with open(filepath, "wb") as out:
            while remaining > 0:
                chunk = self.rfile.read(min(4096, remaining))
                if not chunk:
                    break
                out.write(chunk)
                remaining -= len(chunk)

    def _handle_upload_post(self, target_dir: str) -> None:
        length = self._read_content_length()
        if length is None:
            self.send_response(400)
            self.end_headers()
            return

        filename = safe_filename(self.headers.get("X-Filename"))
        if filename is None:
            self._discard_body(length)
            self.send_response(400)
            self.end_headers()
            return

        resolved = resolved_path_in_dir(target_dir, filename)
        if resolved is None:
            self._discard_body(length)
            self.send_response(400)
            self.end_headers()
            return

        self._stream_body_to_file(resolved, length)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/api/upload/phone"):
            self._handle_upload_post(PHONE_UPLOAD_DIR)
            return
        if path == "/api/upload/share":
            self._handle_upload_post(LAPTOP_SHARE_DIR)
            return

        length = self._read_content_length()
        if length is not None:
            self._discard_body(length)
        self.send_response(404)
        self.end_headers()

    def _send_json(self, payload: object, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _list_share_files(self) -> list[str]:
        names: list[str] = []
        base = os.path.realpath(LAPTOP_SHARE_DIR)
        with os.scandir(base) as it:
            for entry in it:
                if entry.is_file(follow_symlinks=False):
                    names.append(entry.name)
        names.sort(key=str.lower)
        return names

    def _send_share_file(self, filename: str) -> None:
        safe = safe_filename(filename)
        if safe is None:
            self.send_response(400)
            self.end_headers()
            return

        resolved = resolved_path_in_dir(LAPTOP_SHARE_DIR, safe)
        if resolved is None or not os.path.isfile(resolved):
            self.send_response(404)
            self.end_headers()
            return

        ctype, _ = mimetypes.guess_type(resolved)
        if ctype is None:
            ctype = "application/octet-stream"

        size = os.path.getsize(resolved)
        disp_name = safe.replace('"', "'")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header(
            "Content-Disposition",
            f'attachment; filename="{disp_name}"',
        )
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        with open(resolved, "rb") as f:
            self._copy_file_binary(f, self.wfile)

    def _copy_file_binary(self, source: BinaryIO, dest: BinaryIO) -> None:
        while True:
            chunk = source.read(65536)
            if not chunk:
                break
            dest.write(chunk)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/list/share":
            self._send_json(self._list_share_files())
            return

        if path == "/api/share-file":
            query = urllib.parse.parse_qs(parsed.query)
            values = query.get("filename")
            if not values:
                self.send_response(400)
                self.end_headers()
                return
            self._send_share_file(values[0])
            return

        super().do_GET()
