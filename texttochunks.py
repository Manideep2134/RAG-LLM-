from pypdf import PdfReader

# ---------- READ PDF ----------
pdf_path = "data/sample.pdf"
reader = PdfReader(pdf_path)

full_text = ""

for page in reader.pages:
    text = page.extract_text()
    if text:
        full_text += " " + text

print("PDF text extracted successfully!")
print("Total characters:", len(full_text))
print("-" * 50)

# ---------- CHUNKING FUNCTION ----------
def chunk_text(text, chunk_size=300, overlap=50):
    """
    Splits text into overlapping chunks.
    chunk_size: number of words per chunk
    overlap: number of overlapping words
    """
    words = text.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = words[start:end]
        chunks.append(" ".join(chunk))
        start += chunk_size - overlap

    return chunks


# Create chunks
chunks = chunk_text(full_text)

print(f"Total chunks created: {len(chunks)}\n")

# Preview first 2 chunks
for i, chunk in enumerate(chunks[:2]):
    print(f"--- Chunk {i + 1} (preview) ---")
    print(chunk[:500])
    print("\n")
