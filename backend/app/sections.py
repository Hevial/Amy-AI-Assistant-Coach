"""
Cuts documents into sections before they are indexed.

Each Markdown heading starts a section, so a search finds the passage that answers a
question and a citation leads to it, not to a whole file. Every piece keeps its file's
metadata and gets a "section" path such as "1. Format › 1.1 Groups", and a "section_id"
that tells apart two sections with the same path.
"""

import re
from collections.abc import Sequence

from llama_index.core import Document
from llama_index.core.node_parser import MarkdownNodeParser, SentenceSplitter
from llama_index.core.schema import BaseNode

SECTION_SEPARATOR = " › "

# A heading as the parser reads it: # signs, then a space. "#1 seed" is text.
_HEADING = re.compile(r"(#+)\s+(.*)")


def heading_of(line: str) -> str | None:
    """The text of a Markdown heading line, or None when the line is not a heading."""
    match = _HEADING.fullmatch(line.strip())
    return match.group(2).strip() if match else None


def _own_heading(text: str) -> tuple[str | None, str]:
    """The heading on the first line, if any, and the text under it."""
    first_line, _, rest = text.partition("\n")
    heading = heading_of(first_line)
    return (heading, rest) if heading is not None else (None, text)


def _single_title(text: str) -> str | None:
    """The document title: its only level-1 heading, when it has exactly one."""
    titles = re.findall(r"^# +(.*)$", text, flags=re.MULTILINE)
    return titles[0].strip() if len(titles) == 1 else None


def _section(piece: BaseNode, title: str | None) -> str | None:
    """The path of headings above this piece, then its own heading.

    The document title is left out, since the file name already says which document.
    """
    heading, _ = _own_heading(piece.get_content())
    parents = piece.metadata.get("header_path", "").split(SECTION_SEPARATOR)
    parents = [part.strip() for part in parents if part.strip()]
    if title is not None and parents[:1] == [title]:
        parents = parents[1:]
    path = parents + ([heading] if heading else [])
    return SECTION_SEPARATOR.join(path) or None


def split_into_sections(
    documents: Sequence[Document], chunk_size: int, chunk_overlap: int
) -> list[BaseNode]:
    """One piece per section, and more for a section longer than chunk_size tokens.

    A piece that holds only a heading is dropped: its sections follow with it in their
    path. Text without any heading is kept as it is, with no section.
    """
    parser = MarkdownNodeParser(header_path_separator=SECTION_SEPARATOR)
    kept = []
    for document in documents:
        title = _single_title(document.get_content())
        for piece in parser.get_nodes_from_documents([document]):
            _, body = _own_heading(piece.get_content())
            if not body.strip():
                continue
            section = _section(piece, title)
            if section:
                piece.metadata["section"] = section
            # Chunks of one section share it: the engine numbers sections by it.
            piece.metadata["section_id"] = piece.node_id
            # The path is embedded once, as "section"; the id means nothing to a model.
            # New lists: the parser may share one list between all the pieces of a file.
            hidden = ["header_path", "section_id"]
            piece.excluded_embed_metadata_keys = [*piece.excluded_embed_metadata_keys, *hidden]
            piece.excluded_llm_metadata_keys = [*piece.excluded_llm_metadata_keys, *hidden]
            kept.append(piece)
    return SentenceSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)(kept)
