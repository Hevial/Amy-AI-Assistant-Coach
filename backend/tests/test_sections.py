"""Tests for app/sections.py: how documents are cut into sections before indexing."""

from llama_index.core import Document

from app.sections import split_into_sections

RULEBOOK = """# Rulebook

## 1. Format

### 1.1 Groups
Four teams.

### 1.2 Playoffs
Single elimination.
"""


def split(text: str, file_name: str = "rules.md", chunk_size: int = 1024, chunk_overlap: int = 0):
    document = Document(text=text, metadata={"file_name": file_name})
    return split_into_sections([document], chunk_size, chunk_overlap)


def sections(nodes) -> list[str | None]:
    return [node.metadata.get("section") for node in nodes]


def test_each_heading_starts_a_section():
    nodes = split(RULEBOOK)
    assert sections(nodes) == ["1. Format › 1.1 Groups", "1. Format › 1.2 Playoffs"]
    assert "Four teams." in nodes[0].text
    assert "Single elimination." in nodes[1].text


def test_heading_only_pieces_are_dropped():
    """Their heading is already in the path of the sections under them."""
    texts = [node.text.strip() for node in split(RULEBOOK)]
    assert "# Rulebook" not in texts
    assert "## 1. Format" not in texts


def test_text_before_the_first_subheading_is_under_the_document_title():
    nodes = split("# Rulebook\nIntro text.\n\n## A\nBody.")
    assert sections(nodes) == ["Rulebook", "A"]
    assert "Intro text." in nodes[0].text


def test_document_metadata_is_kept():
    assert {node.metadata["file_name"] for node in split(RULEBOOK)} == {"rules.md"}


def test_long_sections_are_split_again():
    long_text = " ".join(f"Sentence number {i} about the map pool." for i in range(400))
    nodes = split(f"# Rulebook\n\n## Maps\n{long_text}", chunk_size=256)
    assert len(nodes) > 1
    assert set(sections(nodes)) == {"Maps"}


def test_text_without_headings_is_kept_without_a_section():
    [node] = split("Just some notes.", file_name="notes.txt")
    assert node.text == "Just some notes."
    assert "section" not in node.metadata


def test_slash_in_a_heading_does_not_break_the_path():
    assert sections(split("# T\n\n## Agents/Roles\nText.")) == ["Agents/Roles"]


def test_the_path_is_embedded_once():
    """The section path goes into the embedded text; the parser's own copy does not."""
    [node] = split("# T\n\n## Maps\nSeven maps.")
    assert "header_path" in node.excluded_embed_metadata_keys
    assert "header_path" in node.excluded_llm_metadata_keys


def test_a_document_without_a_title_keeps_its_first_heading():
    nodes = split("## Buffs\n### Jett\nFaster.\n\n## Nerfs\n### Jett\nSlower.")
    assert sections(nodes) == ["Buffs › Jett", "Nerfs › Jett"]


def test_a_document_with_several_titles_keeps_them():
    nodes = split("# Buffs\n## Jett\nFaster.\n\n# Nerfs\n## Jett\nSlower.")
    assert sections(nodes) == ["Buffs › Jett", "Nerfs › Jett"]


def test_each_section_gets_its_own_id_shared_by_its_chunks():
    long_text = " ".join(f"Sentence number {i} about the map pool." for i in range(400))
    nodes = split(f"# T\n\n## Notes\n{long_text}\n\n## Notes\nShort.", chunk_size=256)
    ids = [node.metadata["section_id"] for node in nodes]
    assert len(set(ids[:-1])) == 1  # the long section, cut into chunks
    assert ids[-1] != ids[0]  # the second "Notes" is another section
    assert "section_id" in nodes[0].excluded_embed_metadata_keys
    assert "section_id" in nodes[0].excluded_llm_metadata_keys


def test_a_hash_without_a_space_is_text():
    [node] = split("#1 seed picks first.", file_name="notes.txt")
    assert node.text == "#1 seed picks first."
    assert "section" not in node.metadata
