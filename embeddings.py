from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import numpy as np

# -------- READ PDF --------
pdf_path = "data/sample.pdf"
reader = PdfReader(pdf_path)

full_text = ""
for page in reader.pages:
    text = page.extract_text()
    if text:
        full_text += " " + text

# -------- CHUNKING --------
def chunk_text(text, chunk_size=300, overlap=50):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = words[start:end]
        chunks.append(" ".join(chunk))
        start += chunk_size - overlap
    return chunks

chunks = chunk_text(full_text)

print(f"Total chunks: {len(chunks)}")

# -------- LOAD EMBEDDING MODEL --------
print("Loading embedding model...")
model = SentenceTransformer("all-mpnet-base-v2")

# -------- GENERATE EMBEDDINGS --------
print("Generating embeddings...")
embeddings = model.encode(chunks)

print("Embeddings generated successfully!")

# -------- SHOW INFO --------
print("Embedding shape:", embeddings.shape)
print("Sample embedding (first 10 values):")
print(embeddings[0][:10])
