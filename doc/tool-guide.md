# Tool Guide — Compiler Internals & Supported Syntax

**Author:** Sanjaya Pradeep  
**Related:** [README](../README.md) | [Architecture](./architecture.md) | [How to Use](./how-to-use.md)

---

## 1. Supported Markdown Syntax

| Feature | Markdown Example | Generated HTML |
| :--- | :--- | :--- |
| Headings (levels 1–6) | `# Title`, `## Subtitle` | `<h1>Title</h1>`, `<h2>Subtitle</h2>` |
| Bold | `**bold**` | `<strong>bold</strong>` |
| Italic | `*italic*` | `<em>italic</em>` |
| Inline code | `` `code` `` | `<code>code</code>` |
| Fenced code block | ```` ```python ... ``` ```` | `<pre><code class="language-python">...</code></pre>` |
| Bullet list | `- item` or `* item` | `<ul><li>item</li></ul>` |
| Numbered list | `1. item` | `<ol><li>item</li></ol>` |
| Blockquote | `> quote` | `<blockquote><p>quote</p></blockquote>` |
| Horizontal rule | `---`, `***`, or `___` | `<hr>` |
| Link | `[Label](https://example.com)` | `<a href="https://example.com" ...>Label</a>` |

---

## 2. Stateful Lexer (`lexer.py`)

Markdown syntax depends on position in a line. `MarkdownLexer` uses three exclusive PLY states:

1. **`INITIAL`:** Recognizes line-start block tokens (`HEADING_OPEN`, `HRULE`, `QUOTE_OPEN`, `BULLET_OPEN`, `ORDERED_OPEN`, `BLANK_LINE`, and opening ```` ``` ```` fences). Any other non-whitespace character switches to `inline`.
2. **`inline`:** Recognizes `LINK`, `BOLD`, `ITALIC`, `INLINE_CODE`, `TEXT`, and returns to `INITIAL` on `NEWLINE`.
3. **`codeblock`:** Consumes literal lines verbatim until a closing ```` ``` ```` fence emits a single `CODE_BLOCK` token carrying `language` and `code`.

---

## 3. BNF Grammar (`syntax_parser.py`)

```text
document      ::= blocks | empty
blocks        ::= blocks block | block
block         ::= heading | hrule | code_block
                | blockquote | bullet_list
                | ordered_list | paragraph | BLANK_LINE
heading       ::= HEADING_OPEN inlines NEWLINE | HEADING_OPEN NEWLINE
hrule         ::= HRULE
code_block    ::= CODE_BLOCK
blockquote    ::= quote_lines
quote_lines   ::= quote_lines quote_line | quote_line
quote_line    ::= QUOTE_OPEN inlines NEWLINE | QUOTE_OPEN NEWLINE
bullet_list   ::= bullet_items
bullet_items  ::= bullet_items bullet_item | bullet_item
bullet_item   ::= BULLET_OPEN inlines NEWLINE | BULLET_OPEN NEWLINE
ordered_list  ::= ordered_items
ordered_items ::= ordered_items ordered_item | ordered_item
ordered_item  ::= ORDERED_OPEN inlines NEWLINE | ORDERED_OPEN NEWLINE
paragraph     ::= para_lines
para_lines    ::= para_lines inlines NEWLINE | inlines NEWLINE
inlines       ::= inlines inline | inline
inline        ::= TEXT | BOLD | ITALIC | INLINE_CODE | LINK
```

The grammar compiles with **0 shift/reduce conflicts** and **0 reduce/reduce conflicts** in `ply.yacc`.

---

## 4. Warning Recovery

Rather than stopping on imperfect Markdown, `md2html` logs structured warnings (`stage`, `line`, `column`, `message`) and recovers safely:

- Unclosed bold marker (`**`)
- Unclosed italic marker (`*`)
- Unclosed inline code marker (`` ` ``)
- Unclosed link target (`[text](url` missing `)`)
- Unclosed fenced code block reaching end-of-file
- Unsafe hyperlink scheme (e.g., `javascript:`) logged at `CODEGEN` stage and rendered as plain text

---

## 5. HTTP API Reference (`server.py`)

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Returns `{"status": "UP", "engine": "PLY (ply.lex + ply.yacc)"}`. |
| `GET` | `/api/samples/demo` | Returns the built-in `samples/demo.md` showcase file. |
| `GET` | `/api/samples/warnings` | Returns `samples/warning_demo.md` demonstrating warning recovery. |
| `POST` | `/api/convert` | Accepts `{"markdown": "...", "title": "..."}` (max `1 MB`) and returns `tokens`, `ast`, `astTree`, `warnings`, `html`, and `stats`. |
