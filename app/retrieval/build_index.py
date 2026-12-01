import os
import json
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def load_kb():

    current_dir = os.path.dirname(os.path.abspath((__file__)))
    inner_dir = os.path.dirname(current_dir)
    main_dir = os.path.dirname(inner_dir)
    file_path = os.path.join(main_dir, "data/kb.json")

    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("File not found")
        return []
        

def build_faiss_index():

# Load KB documents
    kb = load_kb()

    documents = [item["title"] for item in kb]

# Generate Embeddings
    embeddings = model.encode(documents)

# Convert to float (FAISS requirement)
    embeddings = np.array(embeddings).astype("float32")

# Get embedding dimension
    dimension = embeddings.shape[1]

# Create FAISS index
    index = faiss.IndexFlatL2(dimension)

# Add embeddings to index
    index.add(embeddings)

# save index
    faiss.write_index(index, "data/faiss_index.faiss")
    print("FAISS index built and saved successfully.")

build_faiss_index()
