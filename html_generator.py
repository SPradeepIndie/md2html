"""HTML code generator for the md2html DocumentNode AST.

Author: Sanjaya Pradeep
Emits escaped, styled HTML5 output while blocking unsafe URL schemes.
"""

import html
from typing import Dict, List
from urllib.parse import urlparse

from ast_nodes import (
    ASTNode,
    BlockquoteNode,
    BoldNode,
    CodeBlockNode,
    DocumentNode,
    HeadingNode,
    HorizontalRuleNode,
    InlineCodeNode,
    ItalicNode,
    LinkNode,
    ListNode,
    ParagraphNode,
    TextNode,
)

SAFE_SCHEMES = {"", "http", "https", "mailto"}

DEFAULT_CSS = """
:root {
  color-scheme: light;
  --bg: #f8fafc;
  --surface: #ffffff;
  --text: #172030;
  --muted: #516076;
  --border: #dbe3ee;
  --accent: #1d4ed8;
  --code-bg: #f1f5f9;
  --pre-bg: #0f172a;
  --pre-text: #e2e8f0;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.65 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
main {
  max-width: 820px;
  margin: 32px auto;
  padding: 40px 48px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: 0 4px 18px rgba(15, 23, 42, 0.05);
}
h1, h2, h3, h4, h5, h6 {
  line-height: 1.25;
  color: #0f172a;
  margin: 1.4em 0 0.5em;
}
h1 { font-size: 2rem; border-bottom: 2px solid var(--border); padding-bottom: 0.3em; margin-top: 0; }
h2 { font-size: 1.5rem; border-bottom: 1px solid var(--border); padding-bottom: 0.2em; }
h3 { font-size: 1.22rem; }
p { margin: 0.8em 0; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 0.9em;
  background: var(--code-bg);
  padding: 0.12em 0.38em;
  border-radius: 4px;
}
pre {
  background: var(--pre-bg);
  color: var(--pre-text);
  padding: 16px 18px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 1em 0;
}
pre code {
  background: transparent;
  padding: 0;
  color: inherit;
  font-size: 0.88em;
}
blockquote {
  margin: 1em 0;
  padding: 0.5em 1.1em;
  border-left: 4px solid var(--accent);
  background: #eff6ff;
  color: var(--muted);
  border-radius: 0 6px 6px 0;
}
blockquote p { margin: 0.3em 0; }
ul, ol { margin: 0.7em 0; padding-left: 1.6em; }
li { margin: 0.25em 0; }
hr { border: 0; border-top: 1px solid var(--border); margin: 1.8em 0; }
@media (max-width: 640px) {
  main { margin: 0; padding: 24px 20px; border-radius: 0; border: 0; }
}
""".strip()


class HTMLGenerator:
    """Translates a DocumentNode AST into an HTML fragment or full styled web page."""

    def __init__(self) -> None:
        self.warnings: List[Dict[str, object]] = []

    def _safe_url(self, url: str) -> str:
        parsed = urlparse(url.strip())
        if parsed.scheme.lower() in SAFE_SCHEMES:
            return url.strip()
        self.warnings.append(
            {
                "stage": "CODEGEN",
                "line": 0,
                "column": 0,
                "message": f"Blocked unsafe link scheme {parsed.scheme!r}; rendered as plain text.",
            }
        )
        return ""

    def _render_inlines(self, nodes: List[ASTNode]) -> str:
        parts: List[str] = []
        for node in nodes:
            if isinstance(node, TextNode):
                parts.append(html.escape(node.value))
            elif isinstance(node, BoldNode):
                parts.append(f"<strong>{html.escape(node.value)}</strong>")
            elif isinstance(node, ItalicNode):
                parts.append(f"<em>{html.escape(node.value)}</em>")
            elif isinstance(node, InlineCodeNode):
                parts.append(f"<code>{html.escape(node.value)}</code>")
            elif isinstance(node, LinkNode):
                safe = self._safe_url(node.url)
                label = html.escape(node.text)
                if safe:
                    href = html.escape(safe, quote=True)
                    parts.append(
                        f'<a href="{href}" target="_blank" rel="noopener noreferrer">{label}</a>'
                    )
                else:
                    parts.append(label)
        return "".join(parts)

    def render_body(self, doc: DocumentNode) -> str:
        self.warnings = []
        blocks: List[str] = []
        for block in doc.blocks:
            if isinstance(block, HeadingNode):
                level = max(1, min(6, block.level))
                blocks.append(f"<h{level}>{self._render_inlines(block.children)}</h{level}>")
            elif isinstance(block, ParagraphNode):
                blocks.append(f"<p>{self._render_inlines(block.children)}</p>")
            elif isinstance(block, HorizontalRuleNode):
                blocks.append("<hr>")
            elif isinstance(block, CodeBlockNode):
                lang_attr = (
                    f' class="language-{html.escape(block.language, quote=True)}"'
                    if block.language
                    else ""
                )
                blocks.append(f"<pre><code{lang_attr}>{html.escape(block.code)}</code></pre>")
            elif isinstance(block, BlockquoteNode):
                inner = "\n".join(
                    f"  <p>{self._render_inlines(line)}</p>" for line in block.lines
                )
                blocks.append(f"<blockquote>\n{inner}\n</blockquote>")
            elif isinstance(block, ListNode):
                tag = "ol" if block.ordered else "ul"
                items = "\n".join(
                    f"  <li>{self._render_inlines(item.children)}</li>"
                    for item in block.items
                )
                blocks.append(f"<{tag}>\n{items}\n</{tag}>")
        return "\n".join(blocks)

    def _infer_title(self, doc: DocumentNode, fallback: str) -> str:
        for block in doc.blocks:
            if isinstance(block, HeadingNode) and block.level == 1:
                text = "".join(
                    n.value
                    for n in block.children
                    if isinstance(n, (TextNode, BoldNode, ItalicNode, InlineCodeNode))
                ).strip()
                if text:
                    return text
        return fallback

    def render_document(self, doc: DocumentNode, title: str = "Markdown Document") -> str:
        body = self.render_body(doc)
        resolved_title = html.escape(self._infer_title(doc, title))
        return (
            "<!DOCTYPE html>\n"
            '<html lang="en">\n'
            "<head>\n"
            '  <meta charset="UTF-8">\n'
            '  <meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            f"  <title>{resolved_title}</title>\n"
            f"  <style>\n{DEFAULT_CSS}\n  </style>\n"
            "</head>\n"
            "<body>\n"
            "<main>\n"
            f"{body}\n"
            "</main>\n"
            "</body>\n"
            "</html>\n"
        )
