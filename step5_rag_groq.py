import os
import requests
import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from github_loader import load_github_repo

# ---------- LOAD PDF ----------
pdf_reader = PdfReader("data/sample.pdf")
pdf_text = ""

for page in pdf_reader.pages:
    if page.extract_text():
        pdf_text += page.extract_text() + " "

print("PDF loaded")

# ---------- LOAD GITHUB ----------
repo_url = "https://github.com/TonyMckes/conduit-realworld-example-app"

github_text = load_github_repo(repo_url)

# ---------- COMBINE SOURCES ----------
full_text = (
    "SOURCE: PDF DOCUMENT\n" + pdf_text +
    "\n\nSOURCE: GITHUB REPOSITORY\n" + github_text
)

# ---------- CHUNKING ----------
def chunk_text(text, size=300, overlap=100):
    words = text.split()
    chunks = []
    for i in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[i:i + size]))
    return chunks

chunks = chunk_text(full_text)
print(f"Total chunks: {len(chunks)}")

# ---------- EMBEDDINGS ----------
embedder = SentenceTransformer("sentence-transformers/all-mpnet-base-v2")
embeddings = embedder.encode(chunks)

# ---------- FAISS ----------
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(embeddings))
print("FAISS index created")

# ---------- QUERY ----------
query = input("\nAsk a question: ").strip()

query_embedding = embedder.encode([query])
k = min(5, len(chunks))
_, indices = index.search(np.array(query_embedding), k)

context = "\n\n".join([chunks[i] for i in indices[0]])

# ---------- PROMPT ----------
prompt = f"""
You are an expert assistant.

Use ONLY the context below.
You may answer from:
- PDF content
- GitHub source code
- or both

Rules:
- If code is asked, show exact code
- Mention file names when possible
- Do NOT hallucinate

Context:
{context}

Question:
{query}

Answer:
"""

# ---------- GROQ API ----------
api_key = os.getenv("GROQ_API_KEY")

url = "https://api.groq.com/openai/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

payload = {
    "model": "llama-3.1-8b-instant",
    "messages": [
        {"role": "system", "content": "You are a helpful academic and coding assistant."},
        {"role": "user", "content": prompt}
    ],
    "temperature": 0.2,
    "max_tokens": 1200
}

response = requests.post(url, headers=headers, json=payload)
response.raise_for_status()

result = response.json()
answer = result["choices"][0]["message"]["content"]

print("\n--- ANSWER ---\n")
print(answer)
