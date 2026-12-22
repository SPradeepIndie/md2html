"""Vercel serverless endpoint: POST /api/convert (runs PLY md2html pipeline)."""

import json
from http.server import BaseHTTPRequestHandler

try:
    from api._common import MAX_BODY_BYTES, send_json
except ImportError:
    from _common import MAX_BODY_BYTES, send_json

from md2html import convert_markdown


class handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            send_json(self, 400, {"error": "Invalid Content-Length header"})
            return

        if length < 0 or length > MAX_BODY_BYTES:
            send_json(self, 413, {"error": "Payload exceeds 1 MB limit"})
            return

        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            send_json(self, 400, {"error": "Invalid JSON body"})
            return

        markdown = data.get("markdown", "")
        title = data.get("title", "Markdown Document")
        if not isinstance(markdown, str):
            send_json(self, 400, {"error": "'markdown' must be a string"})
            return
        if not isinstance(title, str) or not title.strip():
            title = "Markdown Document"

        result = convert_markdown(markdown, title=title.strip()[:120])
        send_json(self, 200, result)
