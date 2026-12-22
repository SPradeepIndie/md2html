"""PLY-based LALR(1) Syntax Analyzer (BNF parser) for Markdown-to-HTML (md2html).

Author: Sanjaya Pradeep
Builds a structured DocumentNode AST from tokens with zero grammar conflicts.
"""

from typing import Any, Dict, List, Optional, Tuple
import ply.yacc as yacc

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
    ListItemNode,
    ListNode,
    ParagraphNode,
    TextNode,
)
from lexer import MarkdownLexer
from tokens import tokens  # noqa: F401  (required by ply.yacc)


class _TokenFeed:
    """Adapter exposing a pre-tokenized PLY token list to ply.yacc."""

    def __init__(self, tok_list: List[Any]) -> None:
        self._tokens = tok_list
        self._index = 0
        self.lineno = 1

    def token(self) -> Optional[Any]:
        if self._index >= len(self._tokens):
            return None
        tok = self._tokens[self._index]
        self._index += 1
        self.lineno = tok.lineno
        return tok


class MarkdownParser:
    """LALR(1) shift-reduce parser constructing a DocumentNode AST."""

    tokens = tokens

    def __init__(self) -> None:
        self.warnings: List[Dict[str, Any]] = []
        self._lexer_engine = MarkdownLexer()
        self._parser = yacc.yacc(
            module=self,
            debug=False,
            write_tables=False,
            errorlog=yacc.NullLogger(),
        )

    # ------------------------------------------------------------------
    # Grammar productions (BNF)
    # ------------------------------------------------------------------
    def p_document_blocks(self, p: yacc.YaccProduction) -> None:
        "document : blocks"
        p[0] = DocumentNode(blocks=[b for b in p[1] if b is not None])

    def p_document_empty(self, p: yacc.YaccProduction) -> None:
        "document : empty"
        p[0] = DocumentNode(blocks=[])

    def p_blocks_append(self, p: yacc.YaccProduction) -> None:
        "blocks : blocks block"
        p[1].append(p[2])
        p[0] = p[1]

    def p_blocks_single(self, p: yacc.YaccProduction) -> None:
        "blocks : block"
        p[0] = [p[1]]

    def p_block(self, p: yacc.YaccProduction) -> None:
        """block : heading
                 | hrule
                 | code_block
                 | blockquote
                 | bullet_list
                 | ordered_list
                 | paragraph"""
        p[0] = p[1]

    def p_block_blank(self, p: yacc.YaccProduction) -> None:
        "block : BLANK_LINE"
        p[0] = None

    def p_heading(self, p: yacc.YaccProduction) -> None:
        "heading : HEADING_OPEN inlines NEWLINE"
        p[0] = HeadingNode(level=p[1], children=p[2])

    def p_heading_empty(self, p: yacc.YaccProduction) -> None:
        "heading : HEADING_OPEN NEWLINE"
        p[0] = HeadingNode(level=p[1], children=[])

    def p_hrule(self, p: yacc.YaccProduction) -> None:
        "hrule : HRULE"
        p[0] = HorizontalRuleNode()

    def p_code_block(self, p: yacc.YaccProduction) -> None:
        "code_block : CODE_BLOCK"
        p[0] = CodeBlockNode(language=p[1]["language"], code=p[1]["code"])

    def p_blockquote(self, p: yacc.YaccProduction) -> None:
        "blockquote : quote_lines"
        p[0] = BlockquoteNode(lines=p[1])

    def p_quote_lines_append(self, p: yacc.YaccProduction) -> None:
        "quote_lines : quote_lines quote_line"
        p[1].append(p[2])
        p[0] = p[1]

    def p_quote_lines_single(self, p: yacc.YaccProduction) -> None:
        "quote_lines : quote_line"
        p[0] = [p[1]]

    def p_quote_line(self, p: yacc.YaccProduction) -> None:
        "quote_line : QUOTE_OPEN inlines NEWLINE"
        p[0] = p[2]

    def p_quote_line_empty(self, p: yacc.YaccProduction) -> None:
        "quote_line : QUOTE_OPEN NEWLINE"
        p[0] = [TextNode("")]

    def p_bullet_list(self, p: yacc.YaccProduction) -> None:
        "bullet_list : bullet_items"
        p[0] = ListNode(ordered=False, items=p[1])

    def p_bullet_items_append(self, p: yacc.YaccProduction) -> None:
        "bullet_items : bullet_items bullet_item"
        p[1].append(p[2])
        p[0] = p[1]

    def p_bullet_items_single(self, p: yacc.YaccProduction) -> None:
        "bullet_items : bullet_item"
        p[0] = [p[1]]

    def p_bullet_item(self, p: yacc.YaccProduction) -> None:
        "bullet_item : BULLET_OPEN inlines NEWLINE"
        p[0] = ListItemNode(children=p[2])

    def p_bullet_item_empty(self, p: yacc.YaccProduction) -> None:
        "bullet_item : BULLET_OPEN NEWLINE"
        p[0] = ListItemNode(children=[])

    def p_ordered_list(self, p: yacc.YaccProduction) -> None:
        "ordered_list : ordered_items"
        p[0] = ListNode(ordered=True, items=p[1])

    def p_ordered_items_append(self, p: yacc.YaccProduction) -> None:
        "ordered_items : ordered_items ordered_item"
        p[1].append(p[2])
        p[0] = p[1]

    def p_ordered_items_single(self, p: yacc.YaccProduction) -> None:
        "ordered_items : ordered_item"
        p[0] = [p[1]]

    def p_ordered_item(self, p: yacc.YaccProduction) -> None:
        "ordered_item : ORDERED_OPEN inlines NEWLINE"
        p[0] = ListItemNode(children=p[2])

    def p_ordered_item_empty(self, p: yacc.YaccProduction) -> None:
        "ordered_item : ORDERED_OPEN NEWLINE"
        p[0] = ListItemNode(children=[])

    def p_paragraph(self, p: yacc.YaccProduction) -> None:
        "paragraph : para_lines"
        merged: List[ASTNode] = []
        for idx, line_nodes in enumerate(p[1]):
            if idx > 0:
                merged.append(TextNode(" "))
            merged.extend(line_nodes)
        p[0] = ParagraphNode(children=merged)

    def p_para_lines_append(self, p: yacc.YaccProduction) -> None:
        "para_lines : para_lines inlines NEWLINE"
        p[1].append(p[2])
        p[0] = p[1]

    def p_para_lines_single(self, p: yacc.YaccProduction) -> None:
        "para_lines : inlines NEWLINE"
        p[0] = [p[1]]

    def p_inlines_append(self, p: yacc.YaccProduction) -> None:
        "inlines : inlines inline"
        p[1].append(p[2])
        p[0] = p[1]

    def p_inlines_single(self, p: yacc.YaccProduction) -> None:
        "inlines : inline"
        p[0] = [p[1]]

    def p_inline_text(self, p: yacc.YaccProduction) -> None:
        "inline : TEXT"
        p[0] = TextNode(value=p[1])

    def p_inline_bold(self, p: yacc.YaccProduction) -> None:
        "inline : BOLD"
        p[0] = BoldNode(value=p[1])

    def p_inline_italic(self, p: yacc.YaccProduction) -> None:
        "inline : ITALIC"
        p[0] = ItalicNode(value=p[1])

    def p_inline_code(self, p: yacc.YaccProduction) -> None:
        "inline : INLINE_CODE"
        p[0] = InlineCodeNode(value=p[1])

    def p_inline_link(self, p: yacc.YaccProduction) -> None:
        "inline : LINK"
        p[0] = LinkNode(text=p[1]["text"], url=p[1]["url"])

    def p_empty(self, p: yacc.YaccProduction) -> None:
        "empty :"
        pass

    def p_error(self, p: Optional[Any]) -> None:
        if p is None:
            self.warnings.append(
                {
                    "stage": "PARSER",
                    "line": 0,
                    "column": 0,
                    "message": "Unexpected end of input",
                }
            )
        else:
            self.warnings.append(
                {
                    "stage": "PARSER",
                    "line": p.lineno,
                    "column": 1,
                    "message": f"Unexpected token {p.type} ({p.value!r})",
                }
            )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def parse(self, source: str) -> Tuple[DocumentNode, List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Parse Markdown text and return (ast, token_records, warnings)."""
        raw_tokens = self._lexer_engine.token_stream(source)
        token_records = []
        for tok in raw_tokens:
            token_records.append(
                {
                    "type": tok.type,
                    "value": tok.value,
                    "line": tok.lineno,
                    "column": self._lexer_engine._col(tok.lexpos),
                }
            )
        self.warnings = list(self._lexer_engine.warnings)
        ast = self._parser.parse(lexer=_TokenFeed(raw_tokens))
        if ast is None:
            ast = DocumentNode(blocks=[])
        return ast, token_records, list(self.warnings)
