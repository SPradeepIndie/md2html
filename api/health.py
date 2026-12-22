"""Vercel serverless endpoint: GET /api/health."""

from http.server import BaseHTTPRequestHandler

try:
    from api._common import send_json
except ImportError:
    from _common import send_json


class handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        send_json(self, 200, {"status": "UP", "engine": "PLY (ply.lex + ply.yacc)"})
