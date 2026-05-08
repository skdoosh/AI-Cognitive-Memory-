import sys
import os

from memory_engine import initialize_memory, add_memory
from document_ingest import ingest_pdf

if __name__ == "__main__":
    print("Initializing memory...")
    memory_data, index = initialize_memory()
    
    file_path = os.path.join("documents", "unit 1.pdf")
    if os.path.exists(file_path):
        print(f"Ingesting {file_path}...")
        count = ingest_pdf(file_path, "unit 1.pdf", add_memory, memory_data, index)
        print(f"Ingested {count} chunks.")
    else:
        print(f"File not found: {file_path}")
