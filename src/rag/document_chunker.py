"""Section-aware Markdown chunking with source and access metadata."""

import re
from typing import Any

HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


def _split_long_paragraph(paragraph: str, max_chars: int) -> list[str]:
    """Split an oversized paragraph at word boundaries where possible."""
    words = paragraph.split()
    pieces: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars or not current:
            current = candidate
        else:
            pieces.append(current)
            current = word
    if current:
        pieces.append(current)
    return pieces


def _split_section_text(text: str, max_chars: int) -> list[str]:
    """Pack paragraphs together without crossing a Markdown section boundary."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        parts = _split_long_paragraph(paragraph, max_chars)
        for part in parts:
            candidate = f"{current}\n\n{part}".strip() if current else part
            if len(candidate) <= max_chars:
                current = candidate
            else:
                if current:
                    chunks.append(current)
                current = part
    if current:
        chunks.append(current)
    return chunks


def _extract_sections(content: str) -> list[dict[str, Any]]:
    """Split content at headings and retain the full heading hierarchy."""
    sections: list[dict[str, Any]] = []
    heading_stack: list[tuple[int, str]] = []
    current_lines: list[str] = []
    current_title = "Introduction"
    current_level = 0

    def flush() -> None:
        text = "\n".join(current_lines).strip()
        if text:
            sections.append({
                "section_title": current_title,
                "section_path": " > ".join(title for _, title in heading_stack) or "Introduction",
                "heading_level": current_level,
                "text": text,
            })

    for line in content.splitlines():
        match = HEADING_PATTERN.match(line)
        if not match:
            current_lines.append(line)
            continue

        flush()
        level = len(match.group(1))
        title = match.group(2).strip()
        heading_stack = [(depth, name) for depth, name in heading_stack if depth < level]
        heading_stack.append((level, title))
        current_title = title
        current_level = level
        current_lines = []

    flush()
    return sections or [{
        "section_title": "Full document",
        "section_path": "Full document",
        "heading_level": 0,
        "text": content.strip(),
    }]


def chunk_document(document: dict, chunk_size: int = 1200) -> list[dict[str, Any]]:
    """Create chunks that stay within sections and carry citation/access fields."""
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    chunks: list[dict[str, Any]] = []
    chunk_number = 1
    version_suffix = re.sub(r"[^a-zA-Z0-9]+", "-", str(document.get("version", ""))).strip("-")
    document_key = document["document_id"] + (f"-v{version_suffix}" if version_suffix else "")
    for section in _extract_sections(document.get("content", "")):
        section_chunks = _split_section_text(section["text"], chunk_size)
        for section_chunk in section_chunks:
            citation = f"{document.get('title', document['filename'])} → {section['section_path']}"
            chunks.append({
                "chunk_id": f"{document_key}-chunk-{chunk_number:03d}",
                "document_id": document["document_id"],
                "document_title": document.get("title", document["filename"]),
                "filename": document["filename"],
                "source_path": document.get("source_path", document["filename"]),
                "team": document.get("team", "all"),
                "date": document.get("date", ""),
                "version": document.get("version", ""),
                "status": document.get("status", "current"),
                "confidentiality": document.get("confidentiality", ""),
                "category": document.get("category"),
                "document_type": document.get("document_type"),
                "section_title": section["section_title"],
                "section_path": section["section_path"],
                "heading_level": section["heading_level"],
                "citation": citation,
                "content": section_chunk,
            })
            chunk_number += 1
    return chunks


def chunk_documents(documents: list, chunk_size: int = 1200) -> list[dict[str, Any]]:
    """Chunk a collection of documents."""
    return [
        chunk
        for document in documents
        for chunk in chunk_document(document, chunk_size=chunk_size)
    ]
