"""Token specification for the Markdown-to-HTML (md2html) PLY front-end.

Author: Sanjaya Pradeep
Declares all block-level and inline terminal tokens emitted by the lexer.
"""

tokens = (
    # Block-level tokens (emitted in INITIAL state)
    "HEADING_OPEN",
    "HRULE",
    "QUOTE_OPEN",
    "BULLET_OPEN",
    "ORDERED_OPEN",
    "CODE_BLOCK",
    "BLANK_LINE",
    # Line terminator (emitted in inline state)
    "NEWLINE",
    # Inline tokens (emitted in inline state)
    "LINK",
    "BOLD",
    "ITALIC",
    "INLINE_CODE",
    "TEXT",
)

BLOCK_TOKENS = {
    "HEADING_OPEN",
    "HRULE",
    "QUOTE_OPEN",
    "BULLET_OPEN",
    "ORDERED_OPEN",
    "CODE_BLOCK",
    "BLANK_LINE",
}

INLINE_TOKENS = {
    "LINK",
    "BOLD",
    "ITALIC",
    "INLINE_CODE",
    "TEXT",
}
