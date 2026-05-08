import os
import json
import faiss
import numpy as np

index = faiss.IndexFlatIP(5)
index.add(np.random.rand(10, 5).astype('float32'))
print(index.reconstruct(0))
