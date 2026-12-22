"""CLI driver for the PLY-based Markdown-to-HTML (md2html) compiler.

Author: Sanjaya Pradeep
Runs the lexer -> parser -> HTML generator pipeline and exposes CLI flags.
"""

import argparse
from pathlib import Path
import webbrowser
from typing import Any, Dict, List

from html_generator import HTMLGenerator
from syntax_parser import MarkdownParser


def format_token_table(token_records: List[Dict[str, Any]]) -> str:
    header = f"{'#':>3}  {'Line:Col':<9}  {'TOKEN':<14}  VALUE"
    sep = "-" * 68
    lines = [header, sep]
    for idx, rec in enumerate(token_records, start=1):
        coord = f"{rec['line']}:{rec['column']}"
        val = repr(rec["value"])
        if len(val) > 40:
            val = val[:37] + "..."
        lines.append(f"{idx:>3}  {coord:<9}  {rec['type']:<14}  {val}")
    return "\n".join(lines)


def format_warnings(warnings: List[Dict[str, Any]]) -> str:
    if not warnings:
        return "No warnings or errors."
    lines = []
    for w in warnings:
        loc = f"line {w['line']}, col {w['column']}" if w["line"] else "document"
        lines.append(f"[{w['stage']}] {loc}: {w['message']}")
    return "\n".join(lines)


def convert_markdown(source: str, title: str = "Markdown Document") -> Dict[str, Any]:
    """Run the complete PLY lexer -> parser -> HTML code generator pipeline."""
    parser = MarkdownParser()
    ast, token_records, warnings = parser.parse(source)
    generator = HTMLGenerator()
    full_html = generator.render_document(ast, title=title)
    all_warnings = warnings + generator.warnings
    return {
        "tokens": token_records,
        "ast": ast.to_dict(),
        "astTree": ast.render_ascii_tree(),
        "warnings": all_warnings,
        "html": full_html,
        "stats": {
            "tokenCount": len(token_records),
            "blockCount": len(ast.blocks),
            "warningCount": len(all_warnings),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Convert a Markdown (.md) file into a styled HTML web page using PLY."
    )
    ap.add_argument("input", help="Path to the input Markdown (.md) file")
    ap.add_argument("-o", "--output", help="Output HTML file path (default: <input>.html)")
    ap.add_argument("--tokens", action="store_true", help="Print the PLY lexer token table")
    ap.add_argument("--tree", action="store_true", help="Print the parsed AST tree")
    ap.add_argument("--open", action="store_true", help="Open generated HTML in the default browser")
    args = ap.parse_args()

    in_path = Path(args.input).resolve()
    if not in_path.is_file():
        raise SystemExit(f"Input file not found: {in_path}")

    source = in_path.read_text(encoding="utf-8")
    result = convert_markdown(source, title=in_path.stem)

    out_path = Path(args.output).resolve() if args.output else in_path.with_suffix(".html")
    out_path.write_text(result["html"], encoding="utf-8")

    if args.tokens:
        print("=== LEXER TOKENS (ply.lex) ===")
        print(format_token_table(result["tokens"]))
        print()

    if args.tree:
        print("=== ABSTRACT SYNTAX TREE (ply.yacc) ===")
        print(result["astTree"])
        print()

    print("=== DIAGNOSTICS ===")
    print(format_warnings(result["warnings"]))
    print()
    print(
        f"Converted {in_path.name} -> {out_path} "
        f"({result['stats']['tokenCount']} tokens, "
        f"{result['stats']['blockCount']} blocks, "
        f"{result['stats']['warningCount']} warnings)"
    )

    if args.open:
        webbrowser.open(out_path.as_uri())


if __name__ == "__main__":
    main()
