#!/usr/bin/env python3
"""Standalone launcher for the RAG Agent Web UI (no interactive CLI)."""
import os
import sys
import time
import datetime

os.environ.setdefault("HOST", "0.0.0.0")
os.environ.setdefault("PORT", "5000")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag.agent_server import start_server, PORT, HOST
from rag.vectordb import build_vector_db


def main():
    print(f"Initializing empty vector database...", flush=True)
    try:
        collection, doc_chunk_counts = build_vector_db([])
    except Exception as e:
        print(f"Vector DB init failed (continuing without): {e}", flush=True)
        collection, doc_chunk_counts = None, {}

    print(f"Starting Agent Web UI on http://{HOST}:{PORT} ...", flush=True)
    start_server(
        collection=collection,
        model="",
        messages=[],
        doc_chunk_counts=doc_chunk_counts,
        selected_paths=[],
        chunk_offset=0,
        session_start=datetime.datetime.now().isoformat(),
        voice_enabled=False,
    )

    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        print("Shutting down...", flush=True)


if __name__ == "__main__":
    main()
