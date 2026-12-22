"""PLY-based Lexical Analyzer (DFA scanner) for Markdown-to-HTML (md2html).

Author: Sanjaya Pradeep
Tokenizes Markdown using three exclusive states and logs recovery warnings.
"""

from typing import Any, Dict, List, Tuple
import ply.lex as lex

from tokens import tokens  # noqa: F401  (required by ply.lex)


class MarkdownLexer:
    """Stateful DFA scanner using three exclusive PLY states:
    - INITIAL: matches line-start block constructs (#, ---, >, -, 1., ```)
    - inline:  matches inline constructs (**bold**, *italic*, `code`, [link](url))
    - codeblock: consumes raw literal lines inside fenced ``` code blocks
    """

    tokens = tokens
    states = (
        ("inline", "exclusive"),
        ("codeblock", "exclusive"),
    )

    def __init__(self) -> None:
        self.warnings: List[Dict[str, Any]] = []
        self._line_starts: List[int] = [0]
        self._code_lang: str = ""
        self._code_lines: List[str] = []
        self._code_start_line: int = 1
        self._lexer = lex.lex(module=self, debug=False)

    # ------------------------------------------------------------------
    # Coordinate helper
    # ------------------------------------------------------------------
    def _col(self, lexpos: int) -> int:
        line_start = self._line_starts[-1]
        for start in reversed(self._line_starts):
            if start <= lexpos:
                line_start = start
                break
        return (lexpos - line_start) + 1

    def _warn(self, message: str, lineno: int, lexpos: int) -> None:
        self.warnings.append(
            {
                "stage": "LEXER",
                "line": lineno,
                "column": self._col(lexpos),
                "message": message,
            }
        )

    # ------------------------------------------------------------------
    # INITIAL state (line-start block markers)
    # ------------------------------------------------------------------
    def t_CODE_OPEN(self, t: lex.LexToken) -> None:
        r"```[^\n]*\n?"
        info = t.value[3:].strip()
        self._code_lang = info.split()[0] if info else ""
        self._code_lines = []
        self._code_start_line = t.lexer.lineno
        if t.value.endswith("\n"):
            t.lexer.lineno += 1
            self._line_starts.append(t.lexer.lexpos)
        t.lexer.begin("codeblock")

    def t_HEADING_OPEN(self, t: lex.LexToken) -> lex.LexToken:
        r"\#{1,6}[ \t]+"
        t.value = len(t.value.strip())
        t.lexer.begin("inline")
        return t

    def t_HRULE(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*(?:---+|[*][*][*]+|___+)[ \t]*\n"
        t.lexer.lineno += 1
        self._line_starts.append(t.lexer.lexpos)
        t.value = "---"
        return t

    def t_QUOTE_OPEN(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*>[ \t]?"
        t.lexer.begin("inline")
        return t

    def t_BULLET_OPEN(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*[-*][ \t]+"
        t.lexer.begin("inline")
        return t

    def t_ORDERED_OPEN(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*\d+\.[ \t]+"
        t.lexer.begin("inline")
        return t

    def t_BLANK_LINE(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*\n"
        t.lexer.lineno += 1
        self._line_starts.append(t.lexer.lexpos)
        t.value = ""
        return t

    def t_ENTER_INLINE(self, t: lex.LexToken) -> None:
        r"[^\s]"
        t.lexer.lexpos -= 1
        t.lexer.begin("inline")

    t_ignore = ""

    def t_error(self, t: lex.LexToken) -> None:
        self._warn(f"Unexpected character {t.value[0]!r}", t.lexer.lineno, t.lexpos)
        t.lexer.skip(1)

    # ------------------------------------------------------------------
    # codeblock exclusive state (literal fenced code content)
    # ------------------------------------------------------------------
    def t_codeblock_CODE_CLOSE(self, t: lex.LexToken) -> lex.LexToken:
        r"[ \t]*```[ \t]*\n"
        code = "".join(self._code_lines)
        if code.endswith("\n"):
            code = code[:-1]
        t.type = "CODE_BLOCK"
        t.value = {"language": self._code_lang, "code": code}
        t.lexer.lineno += 1
        self._line_starts.append(t.lexer.lexpos)
        t.lexer.begin("INITIAL")
        return t

    def t_codeblock_LINE(self, t: lex.LexToken) -> None:
        r"[^\n]*\n"
        self._code_lines.append(t.value)
        t.lexer.lineno += 1
        self._line_starts.append(t.lexer.lexpos)

    def t_codeblock_EOF_LINE(self, t: lex.LexToken) -> None:
        r"[^\n]+"
        self._code_lines.append(t.value)

    t_codeblock_ignore = ""

    def t_codeblock_error(self, t: lex.LexToken) -> None:
        self._code_lines.append(t.value[0])
        t.lexer.skip(1)

    # ------------------------------------------------------------------
    # inline exclusive state (within a single line)
    # ------------------------------------------------------------------
    def t_inline_NEWLINE(self, t: lex.LexToken) -> lex.LexToken:
        r"\n"
        t.lexer.lineno += 1
        self._line_starts.append(t.lexer.lexpos)
        t.lexer.begin("INITIAL")
        return t

    def t_inline_LINK(self, t: lex.LexToken) -> lex.LexToken:
        r"\[[^\]\n]+\]\([^)\s]+\)"
        sep = t.value.index("](")
        text = t.value[1:sep]
        url = t.value[sep + 2 : -1]
        t.value = {"text": text, "url": url}
        return t

    def t_inline_UNCLOSED_LINK(self, t: lex.LexToken) -> lex.LexToken:
        r"\[[^\]\n]+\]\([^)\n]*(?=\n)"
        self._warn("Unclosed link URL (missing ')')", t.lexer.lineno, t.lexpos)
        t.type = "TEXT"
        return t

    def t_inline_BOLD(self, t: lex.LexToken) -> lex.LexToken:
        r"\*\*[^*\n]+?\*\*"
        t.value = t.value[2:-2]
        return t

    def t_inline_ITALIC(self, t: lex.LexToken) -> lex.LexToken:
        r"\*[^*\n]+?\*"
        t.value = t.value[1:-1]
        return t

    def t_inline_INLINE_CODE(self, t: lex.LexToken) -> lex.LexToken:
        r"`[^`\n]+`"
        t.value = t.value[1:-1]
        return t

    def t_inline_UNCLOSED_BOLD(self, t: lex.LexToken) -> lex.LexToken:
        r"\*\*"
        self._warn("Unclosed bold marker '**'", t.lexer.lineno, t.lexpos)
        t.type = "TEXT"
        return t

    def t_inline_UNCLOSED_CODE(self, t: lex.LexToken) -> lex.LexToken:
        r"`"
        self._warn("Unclosed inline code marker '`'", t.lexer.lineno, t.lexpos)
        t.type = "TEXT"
        return t

    def t_inline_UNCLOSED_ITALIC(self, t: lex.LexToken) -> lex.LexToken:
        r"\*"
        self._warn("Unclosed italic marker '*'", t.lexer.lineno, t.lexpos)
        t.type = "TEXT"
        return t

    def t_inline_TEXT(self, t: lex.LexToken) -> lex.LexToken:
        r"[^*`\[\n]+"
        return t

    def t_inline_LBRACKET(self, t: lex.LexToken) -> lex.LexToken:
        r"\["
        t.type = "TEXT"
        return t

    t_inline_ignore = ""

    def t_inline_error(self, t: lex.LexToken) -> None:
        self._warn(f"Unexpected inline character {t.value[0]!r}", t.lexer.lineno, t.lexpos)
        t.lexer.skip(1)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def _prepare(self, source: str) -> str:
        normalized = source.replace("\r\n", "\n").replace("\r", "\n")
        if normalized and not normalized.endswith("\n"):
            normalized += "\n"
        self.warnings = []
        self._line_starts = [0]
        self._code_lang = ""
        self._code_lines = []
        self._code_start_line = 1
        self._lexer.lineno = 1
        self._lexer.begin("INITIAL")
        self._lexer.input(normalized)
        return normalized

    def _eof_codeblock_token(self) -> lex.LexToken | None:
        if self._lexer.current_state() != "codeblock":
            return None
        self.warnings.append(
            {
                "stage": "LEXER",
                "line": self._code_start_line,
                "column": 1,
                "message": f"Unclosed fenced code block opened at line {self._code_start_line} (missing closing '```')",
            }
        )
        code = "".join(self._code_lines)
        if code.endswith("\n"):
            code = code[:-1]
        tok = lex.LexToken()
        tok.type = "CODE_BLOCK"
        tok.value = {"language": self._code_lang, "code": code}
        tok.lineno = self._code_start_line
        tok.lexpos = 0
        self._lexer.begin("INITIAL")
        return tok

    def tokenize(self, source: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Return (token_records, warnings) for display/CLI/web inspection."""
        self._prepare(source)
        records: List[Dict[str, Any]] = []
        while True:
            tok = self._lexer.token()
            if tok is None:
                break
            records.append(
                {
                    "type": tok.type,
                    "value": tok.value,
                    "line": tok.lineno,
                    "column": self._col(tok.lexpos),
                }
            )
        eof_tok = self._eof_codeblock_token()
        if eof_tok is not None:
            records.append(
                {
                    "type": eof_tok.type,
                    "value": eof_tok.value,
                    "line": eof_tok.lineno,
                    "column": 1,
                }
            )
        return records, list(self.warnings)

    def token_stream(self, source: str) -> List[lex.LexToken]:
        """Return raw PLY LexToken list suitable for feeding into ply.yacc."""
        self._prepare(source)
        out: List[lex.LexToken] = []
        while True:
            tok = self._lexer.token()
            if tok is None:
                break
            out.append(tok)
        eof_tok = self._eof_codeblock_token()
        if eof_tok is not None:
            out.append(eof_tok)
        return out
