from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np


# ---------- READ PDF ----------
reader = PdfReader("data/sample.pdf")
full_text = ""

for page in reader.pages:
    text = page.extract_text()
    if text:
        full_text += " " + text

# ---------- CHUNKING ----------
def chunk_text(text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks

chunks = chunk_text(full_text)
print("Total chunks:", len(chunks))

# ---------- EMBEDDINGS ----------
model = SentenceTransformer(
    "sentence-transformers/all-mpnet-base-v2",
    device="cpu"
)

chunk_embeddings = model.encode(chunks)
dimension = chunk_embeddings.shape[1]

# ---------- FAISS INDEX ----------
# -------- FAISS INDEX --------
index = faiss.IndexFlatL2(dimension)
index.add(np.array(chunk_embeddings))

print("FAISS index created with", index.ntotal, "vectors")

# ---------- USER QUERY ----------
query = input("\nEnter your question: ")

query_embedding = model.encode([query])

# ---------- SEARCH ----------
k = 1  # top-1 result
distances, indices = index.search(np.array(query_embedding), k)

print("\nMost relevant chunk:\n")
print(chunks[indices[0][0]])
