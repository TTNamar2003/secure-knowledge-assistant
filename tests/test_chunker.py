"""Regression tests for section-aware chunking."""
import unittest

from src.rag.document_chunker import chunk_document


class ChunkerTests(unittest.TestCase):
    def test_splits_by_heading_and_preserves_hierarchy(self):
        document = {
            "document_id": "demo", "title": "Demo", "filename": "demo.md",
            "team": "all", "date": "2026-01-01", "version": "1.0",
            "status": "current",
            "content": "# Main\n\n## First\n\nFirst section text.\n\n## Second\n\nSecond section text."
        }
        chunks = chunk_document(document, chunk_size=100)
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0]["section_path"], "Main > First")
        self.assertEqual(chunks[1]["section_path"], "Main > Second")


if __name__ == "__main__":
    unittest.main()
