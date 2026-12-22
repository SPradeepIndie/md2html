# System Architecture — md2html

**Author:** Sanjaya Pradeep  
**Related:** [README](../README.md) | [Tool Guide](./tool-guide.md) | [How to Use](./how-to-use.md)

---

## 1. High-Level Overview

`md2html` is structured as a classic four-stage compiler pipeline implemented in **Python 3** with **PLY 3.11** (`ply.lex` and `ply.yacc`). Both the command-line driver (`md2html.py`) and the web studio (`server.py` + `web/`) invoke the exact same `convert_markdown()` pipeline so CLI and browser outputs remain identical.

```text
+------------------+     +--------------------+     +--------------------+
|  Markdown Input  | --> |   DFA Lexer        | --> |  LALR(1) Parser    |
|  (.md / editor)  |     |   (lexer.py)       |     | (syntax_parser.py) |
+------------------+     | 3 exclusive states |     | BNF grammar        |
                         +--------------------+     +--------------------+
                                                              |
                                                              v
+------------------+     +--------------------+     +--------------------+
|  CLI / Web UI    | <-- |  HTML5 Generator   | <-- |   Document AST     |
| md2html.py /     |     | (html_generator.py)|     |  (ast_nodes.py)    |
| server.py + web/ |     | escaped + safe CSS |     | JSON + ASCII tree  |
+------------------+     +--------------------+     +--------------------+
```

---

## 2. Repository Structure

```text
.
├── tokens.py            # Terminal token definitions (block + inline)
├── ast_nodes.py         # Dataclass AST nodes, JSON export & ASCII tree view
├── lexer.py             # Stateful PLY DFA lexer (INITIAL, inline, codeblock)
├── syntax_parser.py     # Conflict-free PLY LALR(1) BNF parser
├── html_generator.py    # Safe HTML5 + embedded responsive CSS generator
├── md2html.py           # Command-line runner and shared convert_markdown() API
├── server.py            # Local HTTP server & Vercel handler entrypoint
├── requirements.txt     # Runtime dependency (ply==3.11)
├── vercel.json          # Vercel serverless bundling config
├── samples/             # Built-in sample Markdown documents
│   ├── demo.md
│   └── warning_demo.md
├── web/                 # Split-screen browser UI
│   ├── index.html
│   ├── style.css
│   └── app.js
└── doc/                 # Project documentation
    ├── architecture.md
    ├── tool-guide.md
    └── how-to-use.md
```

---

## 3. Component Responsibilities

| Component | Role |
| :--- | :--- |
| **`tokens.py`** | Defines all 13 terminal tokens grouped into block-level and inline-level categories. |
| **`lexer.py`** | Normalizes line endings, tracks 1-based line/column coordinates, switches between three exclusive states (`INITIAL`, `inline`, `codeblock`), and emits recovery warnings for unclosed markers. |
| **`syntax_parser.py`** | Feeds pre-tokenized PLY `LexToken` objects into an LALR(1) shift-reduce grammar (0 shift/reduce conflicts, 0 reduce/reduce conflicts) to build a `DocumentNode` AST. |
| **`ast_nodes.py`** | Provides typed AST nodes with `to_dict()` for JSON API output and `render_ascii_tree()` for CLI/UI inspection. |
| **`html_generator.py`** | Walks the AST to emit a standalone HTML5 document with responsive embedded CSS, inferring `<title>` from the first `<h1>` when available. |
| **`md2html.py`** | Exposes `convert_markdown()` for reuse and provides a command-line interface (`--tokens`, `--tree`, `--output`, `--open`). |
| **`server.py`** | Standard-library `BaseHTTPRequestHandler` serving static assets from `web/` and REST endpoints (`/api/health`, `/api/samples/demo`, `/api/samples/warnings`, `POST /api/convert`). Exports top-level `handler = Md2HtmlHandler` for Vercel. |
| **`web/`** | Lightweight vanilla HTML/CSS/JS split-screen interface with live debounced conversion, sandboxed iframe preview, token table, AST viewer, diagnostics list, upload, copy, and download. |

---

## 4. Security Boundaries

1. **HTML Escaping:** Every text node, inline code span, fenced code block, and link label is escaped with `html.escape(..., quote=True)`.
2. **URL Scheme Filtering:** Hyperlinks are parsed with `urllib.parse.urlparse`. Only relative paths, `http`, `https`, and `mailto` are allowed; unsafe schemes (such as `javascript:` or `data:`) are stripped and logged as `CODEGEN` warnings.
3. **Sandboxed Preview:** The web studio renders converted HTML inside `<iframe sandbox="allow-same-origin">` via `srcdoc`, isolating untrusted markup from the studio page.
4. **Request & Path Guards:** `server.py` caps `POST /api/convert` bodies at `1 MB`, sets `X-Content-Type-Options: nosniff`, and prevents directory traversal outside `web/`.

---

## 5. Deployment Architecture (Vercel)

- `server.py` exports `handler = Md2HtmlHandler`, which Vercel invokes directly as a Python serverless entrypoint with zero rewrite rules.
- `vercel.json` declares `includeFiles` so `web/**`, `samples/**`, and all six compiler modules are bundled alongside `server.py`.
- `requirements.txt` installs `ply==3.11` automatically during the Vercel build.
- Running `python3 server.py` locally starts the exact same handler on `ThreadingHTTPServer` (`http://127.0.0.1:8000` by default, configurable via `HOST` and `PORT`).
