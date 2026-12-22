"""HTTP web server exposing the PLY-based md2html compiler via REST API.

Author: Sanjaya Pradeep
Serves both the local split-screen web studio and the Vercel serverless
entrypoint (via the top-level ``handler`` export).
"""

import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict

from md2html import convert_markdown

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = (BASE_DIR / "web").resolve()
SAMPLES_DIR = (BASE_DIR / "samples").resolve()
MAX_BODY_BYTES = 1 * 1024 * 1024  # 1 MB limit


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: Dict[str, Any]) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.end_headers()
    handler.wfile.write(body)


class Md2HtmlHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args: Any) -> None:
        print(f"[md2html] {self.address_string()} - {fmt % args}")

    def _serve_file(self, target: Path) -> None:
        if not target.is_file():
            self.send_error(404, "Not Found")
            return
        data = target.read_bytes()
        ctype, _ = mimetypes.guess_type(target.name)
        if target.suffix == ".js":
            ctype = "application/javascript"
        elif target.suffix == ".css":
            ctype = "text/css"
        elif target.suffix in {".html", ".md"}:
            ctype = "text/plain" if target.suffix == ".md" else "text/html"
        self.send_response(200)
        self.send_header("Content-Type", f"{ctype or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            _json_response(self, 200, {"status": "UP", "engine": "PLY (ply.lex + ply.yacc)"})
            return

        if path == "/api/samples/demo":
            sample = SAMPLES_DIR / "demo.md"
            _json_response(
                self,
                200,
                {"name": "demo.md", "markdown": sample.read_text(encoding="utf-8")},
            )
            return

        if path == "/api/samples/warnings":
            sample = SAMPLES_DIR / "warning_demo.md"
            _json_response(
                self,
                200,
                {"name": "warning_demo.md", "markdown": sample.read_text(encoding="utf-8")},
            )
            return

        rel = "index.html" if path == "/" else path.lstrip("/")
        candidate = (WEB_DIR / rel).resolve()
        if WEB_DIR not in candidate.parents and candidate != WEB_DIR:
            self.send_error(403, "Forbidden")
            return
        self._serve_file(candidate)

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path != "/api/convert":
            _json_response(self, 404, {"error": "Unknown endpoint"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            _json_response(self, 400, {"error": "Invalid Content-Length header"})
            return

        if length < 0 or length > MAX_BODY_BYTES:
            _json_response(self, 413, {"error": "Payload exceeds 1 MB limit"})
            return

        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            _json_response(self, 400, {"error": "Invalid JSON body"})
            return

        markdown = data.get("markdown", "")
        title = data.get("title", "Markdown Document")
        if not isinstance(markdown, str):
            _json_response(self, 400, {"error": "'markdown' must be a string"})
            return
        if not isinstance(title, str) or not title.strip():
            title = "Markdown Document"

        result = convert_markdown(markdown, title=title.strip()[:120])
        _json_response(self, 200, result)


# Top-level entrypoint required by Vercel's Python serverless runtime.
handler = Md2HtmlHandler


def main() -> None:
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), Md2HtmlHandler)
    print(f"md2html PLY web server running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
