"""Abstract Syntax Tree (AST) node definitions for md2html.

Author: Sanjaya Pradeep
Provides typed AST node classes with JSON serialization and ASCII tree output.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class ASTNode:
    """Base node for the Markdown document AST."""

    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError

    def render_ascii_tree(self, indent: str = "", is_last: bool = True) -> str:
        lines: List[str] = []
        self._format(lines, indent, is_last, is_root=True)
        return "\n".join(lines)

    def _label(self) -> str:
        return self.__class__.__name__

    def _children(self) -> List["ASTNode"]:
        return []

    def _format(
        self,
        lines: List[str],
        indent: str,
        is_last: bool,
        is_root: bool = False,
    ) -> None:
        if is_root:
            lines.append(self._label())
            child_indent = ""
        else:
            branch = "└── " if is_last else "├── "
            lines.append(f"{indent}{branch}{self._label()}")
            child_indent = indent + ("    " if is_last else "│   ")
        children = self._children()
        for idx, child in enumerate(children):
            child._format(lines, child_indent, idx == len(children) - 1)


@dataclass
class TextNode(ASTNode):
    value: str

    def _label(self) -> str:
        return f"Text({self.value!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Text", "value": self.value}


@dataclass
class BoldNode(ASTNode):
    value: str

    def _label(self) -> str:
        return f"Bold({self.value!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Bold", "value": self.value}


@dataclass
class ItalicNode(ASTNode):
    value: str

    def _label(self) -> str:
        return f"Italic({self.value!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Italic", "value": self.value}


@dataclass
class InlineCodeNode(ASTNode):
    value: str

    def _label(self) -> str:
        return f"InlineCode({self.value!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "InlineCode", "value": self.value}


@dataclass
class LinkNode(ASTNode):
    text: str
    url: str

    def _label(self) -> str:
        return f"Link(text={self.text!r}, url={self.url!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "Link", "text": self.text, "url": self.url}


@dataclass
class HeadingNode(ASTNode):
    level: int
    children: List[ASTNode] = field(default_factory=list)

    def _label(self) -> str:
        return f"Heading(level={self.level})"

    def _children(self) -> List[ASTNode]:
        return self.children

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Heading",
            "level": self.level,
            "children": [c.to_dict() for c in self.children],
        }


@dataclass
class ParagraphNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)

    def _label(self) -> str:
        return "Paragraph"

    def _children(self) -> List[ASTNode]:
        return self.children

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Paragraph",
            "children": [c.to_dict() for c in self.children],
        }


@dataclass
class ListItemNode(ASTNode):
    children: List[ASTNode] = field(default_factory=list)

    def _label(self) -> str:
        return "ListItem"

    def _children(self) -> List[ASTNode]:
        return self.children

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "ListItem",
            "children": [c.to_dict() for c in self.children],
        }


@dataclass
class ListNode(ASTNode):
    ordered: bool
    items: List[ListItemNode] = field(default_factory=list)

    def _label(self) -> str:
        kind = "Ordered" if self.ordered else "Unordered"
        return f"List({kind}, items={len(self.items)})"

    def _children(self) -> List[ASTNode]:
        return list(self.items)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "List",
            "ordered": self.ordered,
            "items": [item.to_dict() for item in self.items],
        }


@dataclass
class BlockquoteNode(ASTNode):
    lines: List[List[ASTNode]] = field(default_factory=list)

    def _label(self) -> str:
        return f"Blockquote(lines={len(self.lines)})"

    def _children(self) -> List[ASTNode]:
        return [ParagraphNode(line) for line in self.lines]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Blockquote",
            "lines": [[n.to_dict() for n in line] for line in self.lines],
        }


@dataclass
class CodeBlockNode(ASTNode):
    language: str
    code: str

    def _label(self) -> str:
        lang = self.language or "plain"
        preview = self.code.replace("\n", "\\n")
        if len(preview) > 40:
            preview = preview[:37] + "..."
        return f"CodeBlock(lang={lang!r}, code={preview!r})"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "CodeBlock",
            "language": self.language,
            "code": self.code,
        }


@dataclass
class HorizontalRuleNode(ASTNode):
    def _label(self) -> str:
        return "HorizontalRule"

    def to_dict(self) -> Dict[str, Any]:
        return {"type": "HorizontalRule"}


@dataclass
class DocumentNode(ASTNode):
    blocks: List[ASTNode] = field(default_factory=list)

    def _label(self) -> str:
        return f"Document(blocks={len(self.blocks)})"

    def _children(self) -> List[ASTNode]:
        return self.blocks

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "Document",
            "blocks": [b.to_dict() for b in self.blocks],
        }
