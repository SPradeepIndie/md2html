# Welcome to md2html

**md2html** is a *Markdown-to-HTML* compiler built with **Python** and `PLY` (`ply.lex` and `ply.yacc`).

> Plain `.md` files are hard to read in a basic text editor. Converting them into a styled HTML page lets you view notes cleanly in any web browser.

---

## Features Supported

- **Headings** from `#` through `######`
- *Italic*, **bold**, and `inline code` formatting
- Bullet lists and numbered lists
- Blockquotes and horizontal rules
- Safe clickable links like [Python PLY Docs](https://www.dabeaz.com/ply/)

## Typical Workflow

1. Write or upload any Markdown document.
2. Run the `ply.lex` scanner to tokenize blocks and inline elements.
3. Run the `ply.yacc` LALR(1) parser to construct the AST.
4. Generate a self-contained HTML web page and open it in a browser.

## Sample Code Block

```python
def greet(name: str) -> str:
    return f"Hello, {name}! Your Markdown is now a web page."
```

Enjoy clean reading in your browser!
