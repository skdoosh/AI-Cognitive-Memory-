import json
import faiss
from sentence_transformers import SentenceTransformer

from memory_engine import initialize_memory, recall_with_links

memory_data, index = initialize_memory()

print(f"Total memory size: {len(memory_data)}")
print(f"FAISS index size: {index.ntotal}")

query = "Problem Statement of dl project report"
print(f"Query: {query}")

recalled_all = recall_with_links(query, memory_data, index, top_k=20, max_link_expansion=3)
print(f"Total recalled: {len(recalled_all)}")

factual_recalled = [m for m in recalled_all if m.get('source') != 'conversation']
print(f"Total factual recalled: {len(factual_recalled)}")

for i, m in enumerate(factual_recalled[:5]):
    print(f"\n--- Factual Match {i+1} ---")
    print(f"Source: {m.get('source')}")
    print(f"Content: {m.get('content')[:150]}...")
