"""Load Markdown/text knowledge documents and normalize their metadata."""

from pathlib import Path
import re
from typing import Any

try:
    import yaml
except ImportError:  # Clear error at the point YAML documents are loaded.
    yaml = None

SUPPORTED_EXTENSIONS = {".md", ".txt"}

def _parse_front_matter(content: str) -> tuple[dict[str, Any], str]:
    """Return YAML front matter and body; leave content untouched if absent."""
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, content

    try:
        closing_index = next(
            index for index in range(1, len(lines))
            if lines[index].strip() in {"---", "..."}
        )
    except StopIteration:
        return {}, content

    if yaml is None:
        raise RuntimeError(
            "PyYAML is required to read documents with YAML front matter. "
            "Install dependencies with: pip install -r requirements.txt"
        )

    raw_metadata = yaml.safe_load("\n".join(lines[1:closing_index])) or {}
    if not isinstance(raw_metadata, dict):
        raise ValueError("Document front matter must be a YAML mapping.")
    body = "\n".join(lines[closing_index + 1:]).lstrip()
    return raw_metadata, body


def extract_metadata(content: str) -> dict[str, Any]:
    """Extract YAML front matter from document content."""
    metadata, _ = _parse_front_matter(content)
    if not metadata:
        return {}

    normalized = dict(metadata)
    # Normalize the assignment schema to the existing project vocabulary.
    if "doc_id" in normalized:
        normalized["document_id"] = normalized["doc_id"]
    if "date" in normalized:
        normalized["last_updated"] = str(normalized["date"])
    return normalized


def load_document(file_path: str | Path) -> dict[str, Any]:
    """Read one document and return a normalized document record."""
    path = Path(file_path)
    raw_content = path.read_text(encoding="utf-8")
    metadata = extract_metadata(raw_content)
    _, body = _parse_front_matter(raw_content)

    document_id = metadata.get("document_id") or path.stem
    first_heading = re.search(r"^#\s+(.+?)\s*$", body, re.MULTILINE)
    title = metadata.get("title") or (first_heading.group(1) if first_heading else path.stem.replace("_", " ").title())

    return {
        "document_id": str(document_id),
        "title": str(title),
        "filename": path.name,
        "source_path": str(path),
        "team": str(metadata.get("team", "all")).lower(),
        "date": str(metadata.get("date") or metadata.get("last_updated") or ""),
        "last_updated": str(metadata.get("last_updated") or metadata.get("date") or ""),
        "version": str(metadata.get("version", "")),
        "status": str(metadata.get("status", "current")).lower(),
        "confidentiality": str(metadata.get("confidentiality", "")),
        "category": metadata.get("category"),
        "document_type": metadata.get("document_type"),
        "metadata": metadata,
        "content": body,
    }


def load_documents(data_dir: str | Path, recursive: bool = True) -> list[dict[str, Any]]:
    """Load supported files from a directory (recursively by default)."""
    directory = Path(data_dir)
    if not directory.exists():
        raise FileNotFoundError(f"Document directory not found: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Expected a directory, got: {directory}")

    candidates = directory.rglob("*") if recursive else directory.iterdir()
    documents = []
    for file_path in sorted(candidates):
        if not file_path.is_file() or file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        documents.append(load_document(file_path))
    return documents
