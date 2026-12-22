"""Vercel serverless endpoint: GET /api/samples/demo or /api/samples/warnings."""

from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

try:
    from api._common import SAMPLES_DIR, send_json
except ImportError:
    from _common import SAMPLES_DIR, send_json

SAMPLE_MAP = {
    "demo": "demo.md",
    "warnings": "warning_demo.md",
}


class handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        name = query.get("name", [""])[0]
        if not name:
            tail = parsed.path.rstrip("/").rsplit("/", 1)[-1]
            name = tail

        filename = SAMPLE_MAP.get(name)
        if not filename:
            send_json(self, 404, {"error": "Unknown sample"})
            return

        sample_path = SAMPLES_DIR / filename
        if not sample_path.is_file():
            send_json(self, 404, {"error": "Sample file not found"})
            return

        send_json(
            self,
            200,
            {"name": filename, "markdown": sample_path.read_text(encoding="utf-8")},
        )
