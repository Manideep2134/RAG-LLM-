import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pypdf import PdfReader
from groq import Groq
from github_loader import load_github_repo
import os

# ===============================
# EMBEDDING MODEL
# ===============================
embedder = SentenceTransformer("all-mpnet-base-v2")
dimension = 768

# ===============================
# GLOBAL INDEX + STORAGE
# ===============================
index = None
chunks = []

# ===============================
# GROQ CLIENT
# ===============================
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("WARNING: GROQ_API_KEY not found in environment variables.")
client = Groq(api_key=api_key)

# ===============================
# TEXT CHUNKING
# ===============================
def chunk_text(text, size=300, overlap=100):
    words = text.split()
    data = []
    for i in range(0, len(words), size - overlap):
        data.append(" ".join(words[i:i + size]))
    return data


# ===============================
# REBUILD INDEX
# ===============================
def rebuild_index(text):
    global chunks, index

    print("Rebuilding FAISS index...")

    chunks = chunk_text(text)

    if not chunks:
        print("No text found.")
        return

    embeddings = embedder.encode(chunks)
    embeddings = np.array(embeddings).astype("float32")

    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    print("Index rebuilt.")
    print("Total vectors:", index.ntotal)


# ===============================
# ADD PDF
# ===============================
def add_pdf(file):
    try:
        reader = PdfReader(file)
        text = ""

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "

        if not text.strip():
            return "No readable text in PDF."

        rebuild_index(text)
        return "PDF indexed successfully."
    except Exception as e:
        print(f"PDF indexing error: {e}")
        return f"PDF indexing failed: {e}"


# ===============================
# ADD GITHUB REPO (REAL CONTENT)
# ===============================
def add_github(repo_url):
    try:
        text = load_github_repo(repo_url)
        if not text.strip():
            return "No readable content found in repository."
        
        rebuild_index(text)
        return "GitHub indexed successfully."
    except Exception as e:
        print(f"GitHub indexing error: {e}")
        return f"Failed to fetch repository: {e}"


# ===============================
# QUERY RAG
# ===============================
def query_rag(question):
    global index, chunks

    if index is None or not chunks:
        return "No data loaded yet. Please add a PDF or GitHub repository."

    # -----------------------------
    # PDF/GitHub Mode (Embedding Search)
    # -----------------------------
    q_emb = embedder.encode([question])
    q_emb = np.array(q_emb).astype("float32")

    # Search for top 3 matches
    k = min(3, len(chunks))
    distances, ids = index.search(q_emb, k)

    unique_ids = list(dict.fromkeys(ids[0]))
    context = "\n\n".join([chunks[i] for i in unique_ids if i != -1])

    if not context:
        return "I couldn't find any relevant information in the indexed data."

    prompt = f"""
Extract clean structured answer.

Context:
{context}

Question:
{question}

Answer:
"""

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a helpful assistant. Use the provided context to answer questions accurately."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        print(f"LLM Error: {e}")
        return f"Error generating answer: {e}"