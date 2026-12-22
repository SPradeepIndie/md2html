# md2html — PLY Markdown-to-HTML Compiler & Web Studio

**Course:** CSC4212: Compilers and Theory of Computation (CA2)  
**Author:** K. A. S. P. Katuwawala (`SC/2021/12365`)  
**Institution:** Department of Computer Science, University of Ruhuna

`md2html` converts plain-text Markdown (`.md`) files into clean, self-contained, styled HTML web pages that open nicely in any browser. It implements a formal compiler pipeline using **Python PLY** (`ply.lex` and `ply.yacc`) with zero LALR(1) conflicts.

---

## 1. Directory Layout

```text
md2html/app/
├── tokens.py          # Formal token specification (block + inline)
├── ast_nodes.py       # AST node hierarchy + ASCII tree renderer
├── lexer.py           # Stateful DFA scanner (INITIAL, inline, codeblock)
├── syntax_parser.py   # LALR(1) shift-reduce BNF parser (ply.yacc)
├── html_generator.py  # Safe HTML + embedded CSS code generator
├── md2html.py         # Command-line converter (--tokens, --tree, --open)
├── server.py          # Built-in HTTP server powering the web studio
├── requirements.txt   # ply==3.11
├── samples/
│   ├── demo.md
│   └── warning_demo.md
└── web/
    ├── index.html     # Split-screen Markdown-to-HTML web UI
    ├── style.css
    └── app.js
```

---

## 2. Requirements & Setup

```bash
python3 -m pip install -r requirements.txt
```

Only `ply==3.11` is required. The web server uses Python's standard library (`http.server`).

---

## 3. Command-Line Usage

```bash
# Convert demo.md -> demo.html
python3 md2html.py samples/demo.md

# Show PLY token table and AST tree
python3 md2html.py samples/demo.md --tokens --tree

# Test warning detection on unclosed markers
python3 md2html.py samples/warning_demo.md

# Convert and open in your web browser
python3 md2html.py samples/demo.md --open
```

---

## 4. Web Studio Usage (Local)

```bash
python3 server.py
```

Open `http://127.0.0.1:8000` in your browser. Features:
- Live Markdown editor calling `POST /api/convert` (powered directly by `ply.lex` + `ply.yacc`).
- Upload any `.md` file from your computer or load built-in samples.
- Five output tabs: **Preview** (sandboxed iframe), **HTML Code**, **Tokens**, **AST**, and **Diagnostics**.
- One-click **Copy HTML** and **Download `.html`**.

---

## 5. Deploying to Vercel (with Live PLY Backend)

This folder is ready to deploy directly to **Vercel** using Python serverless functions (`api/`):
1. Push the contents of `md2html/app/` to a GitHub repository (if pushing the full parent repo instead, set Vercel's **Root Directory** to `md2html/app` — or keep this folder as the repo root).
2. In Vercel, click **Add New Project** → import your GitHub repository.
3. Keep defaults (**Framework Preset:** `Other`; `vercel.json` sets `outputDirectory: "web"` and routes `/api/*` to the Python PLY functions, and `requirements.txt` installs `ply==3.11`).
4. Click **Deploy**.

### Vercel Serverless Layout
- `vercel.json` — static output directory (`web/`), `includeFiles`, and `/api/*` rewrites.
- `api/health.py` — `GET /api/health`
- `api/convert.py` — `POST /api/convert` (runs `ply.lex`, `ply.yacc`, and `HTMLGenerator`)
- `api/samples.py` — `GET /api/samples/demo` and `GET /api/samples/warnings`
- `api/_common.py` — shared path & JSON helpers (`_` prefix is not exposed as a route)

*(Local `python3 server.py` continues to work unchanged. GitHub Pages alone only serves static files and cannot run Python/PLY.)*
