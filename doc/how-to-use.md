# How to Use — Clone, Run & Deploy

**Author:** Sanjaya Pradeep  
**Related:** [README](../README.md) | [Architecture](./architecture.md) | [Tool Guide](./tool-guide.md)

---

## 1. Prerequisites

- **Python 3.8+** (`python3 --version`)
- **pip** (`python3 -m pip --version`)
- **Git** (optional, for cloning from GitHub)

---

## 2. Clone and Install

```bash
git clone <YOUR_GITHUB_REPO_URL>
cd <REPO_FOLDER>
python3 -m pip install -r requirements.txt
```

Only `ply==3.11` is installed; no other third-party packages are required.

---

## 3. Run on the Command Line (`md2html.py`)

```bash
# Convert a Markdown file to HTML (creates samples/demo.html)
python3 md2html.py samples/demo.md

# Save output to a custom location
python3 md2html.py samples/demo.md -o my_page.html

# Inspect lexer tokens and the parsed AST tree
python3 md2html.py samples/demo.md --tokens --tree

# Test warning detection on malformed Markdown
python3 md2html.py samples/warning_demo.md

# Convert and immediately open in your default web browser
python3 md2html.py samples/demo.md --open
```

---

## 4. Run the Web Studio Locally (`server.py`)

```bash
python3 server.py
```

Open **`http://127.0.0.1:8000`** in your browser:
1. Type/paste Markdown, click **Load Demo** / **Warning Sample**, or click **Upload .md**.
2. Inspect output across **Preview**, **HTML Code**, **Tokens**, **AST**, and **Diagnostics**.
3. Click **Copy HTML** or **Download .html** to export your standalone web page.

Optional environment variables:
- `HOST` — bind address (default `127.0.0.1`)
- `PORT` — port number (default `8000`)

---

## 5. Deploy to Vercel

**Live Deployed URL:** *(To be added after deployment completes)*

1. Push this repository to GitHub.
2. Open [vercel.com](https://vercel.com), click **Add New Project**, and import the repository.
3. Keep the default project settings — `vercel.json` automatically configures `server.py` (which exports `handler = Md2HtmlHandler`) and bundles `web/**`, `samples/**`, and the compiler modules, while `requirements.txt` installs `ply==3.11`.
4. Click **Deploy**.
