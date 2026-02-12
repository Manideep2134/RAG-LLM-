import os
import faiss
import numpy as np
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from groq import Groq

# 1. Configuration
PDF_PATH = "data/sample.pdf"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    print("WARNING: GROQ_API_KEY not found in environment variables.")
MODEL_NAME = "llama-3.1-8b-instant"

# 2. Initialize Models
print("Loading embedding model...")
embedder = SentenceTransformer("all-mpnet-base-v2")
client = Groq(api_key=GROQ_API_KEY)

# 3. Load and Process PDF
def load_pdf(path):
    print(f"Loading PDF: {path}")
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        content = page.extract_text()
        if content:
            text += content + " "
    return text

def chunk_text(text, size=500, overlap=100):
    words = text.split()
    chunks = []
    for i in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[i:i + size]))
    return chunks

raw_text = load_pdf(PDF_PATH)
chunks = chunk_text(raw_text)
print(f"Created {len(chunks)} chunks.")

# 4. Create FAISS Index
print("Creating embeddings and index...")
embeddings = embedder.encode(chunks)
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(embeddings).astype("float32"))
print("Index ready.")

# 5. Query Function
def ask_question(question):
    # Search
    q_emb = embedder.encode([question])
    distances, indices = index.search(np.array(q_emb).astype("float32"), k=3)
    
    # Context
    relevant_chunks = [chunks[i] for i in indices[0] if i != -1]
    context = "\n\n".join(relevant_chunks)
    
    # Prompt
    prompt = f"""
    Use the following context to answer the question.
    Context:
    {context}
    
    Question: {question}
    Answer:
    """
    
    # LLM Call
    completion = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.1
    )
    return completion.choices[0].message.content

# 6. Interactive Loop
if __name__ == "__main__":
    print("\n--- RAG System Ready ---")
    while True:
        user_query = input("\nAsk a question (or type 'exit'): ")
        if user_query.lower() in ['exit', 'quit']:
            break
        
        try:
            answer = ask_question(user_query)
            print("\nANSWER:")
            print(answer)
        except Exception as e:
            print(f"Error: {e}")
