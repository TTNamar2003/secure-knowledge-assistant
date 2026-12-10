"""Load knowledge documents and print ingestion/chunking statistics."""
import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.rag.document_loader import load_documents
from src.rag.document_chunker import chunk_documents


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--docs-dir",
        default="data/raw/ttn-docs",
        help="Path to the Markdown knowledge documents",
    )
    parser.add_argument("--chunk-size", type=int, default=1200)
    args = parser.parse_args()

    directory = Path(args.docs_dir)
    documents = load_documents(directory)
    chunks = chunk_documents(documents, chunk_size=args.chunk_size)
    print(f"\n[ttn-docs] {directory}")
    print(f"Documents: {len(documents)} | Chunks: {len(chunks)}")
    for document in documents:
        print(
            f"- {document['document_id']} | team={document['team']} "
            f"| version={document['version']} | status={document['status']}"
        )
    for chunk in chunks[:2]:
        print(f"  Sample: {chunk['chunk_id']} -> {chunk['citation']}")


if __name__ == "__main__":
    main()