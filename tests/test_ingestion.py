from pathlib import Path
import tempfile
import unittest

from src.rag.document_loader import load_document, load_documents
from src.rag.document_chunker import chunk_document


class DocumentIngestionTests(unittest.TestCase):
    def test_yaml_front_matter_is_normalized(self):
        content = """---\ntitle: Leave Policy\ndoc_id: hr-leave\nteam: hr\ndate: 2026-01-15\nversion: 2.0\nstatus: current\n---\n\n# Leave Policy\n\n## Annual Leave\n\nEmployees receive 24 days.\n"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "leave.md"
            path.write_text(content, encoding="utf-8")
            document = load_document(path)

        self.assertEqual(document["document_id"], "hr-leave")
        self.assertEqual(document["team"], "hr")
        self.assertEqual(document["version"], "2.0")
        self.assertIn("Employees receive 24 days", document["content"])
        self.assertNotIn("doc_id:", document["content"])

    def test_chunker_preserves_section_path_and_access_metadata(self):
        document = {
            "document_id": "hr-leave", "title": "Leave Policy",
            "filename": "leave.md", "team": "hr", "date": "2026-01-15",
            "version": "2.0", "status": "current", "content":
            "# Leave Policy\n\n## Annual Leave\n\nEmployees receive 24 days.\n\n## Sick Leave\n\nEmployees receive 12 days."
        }
        chunks = chunk_document(document, chunk_size=100)
        self.assertEqual(len(chunks), 2)
        self.assertEqual(chunks[0]["section_path"], "Leave Policy > Annual Leave")
        self.assertEqual(chunks[1]["section_title"], "Sick Leave")
        self.assertEqual(chunks[0]["team"], "hr")
        self.assertIn("Leave Policy → Leave Policy > Annual Leave", chunks[0]["citation"])

    def test_real_document_folders_load_recursively(self):
        project_root = Path(__file__).resolve().parents[1]
        ttn_docs = load_documents(project_root / "data" / "raw" / "ttn-docs")
        self.assertEqual(len(ttn_docs), 12)
        all_chunks = [chunk for doc in ttn_docs for chunk in chunk_document(doc)]
        chunk_ids = [chunk["chunk_id"] for chunk in all_chunks]
        self.assertEqual(len(chunk_ids), len(set(chunk_ids)))


if __name__ == "__main__":
    unittest.main()
