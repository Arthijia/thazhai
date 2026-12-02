from llm import ask
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from pypdf import PdfReader

def read_pdf(file):
    reader = PdfReader(file)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append({"source": file.name, "page": i, "text": text})
    return pages

def make_chunks(pages, size=800, overlap=150):
    chunks = []
    for p in pages:
        t = p["text"]
        for i in range(0, len(t), size - overlap):
            piece = t[i:i + size].strip()
            if piece:
                chunks.append({"source": p["source"], "page": p["page"], "text": piece,
                               "region": p.get("region", "Uploaded")})
    return chunks

def search(chunks, question, k=6, nxt=5):
    texts = [c["text"] for c in chunks]
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vec.fit_transform(texts + [question])
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    top = [i for i in scores.argsort()[::-1][:k] if scores[i] > 0]
    keep = set()
    for i in top:
        for j in range(i, min(i + nxt + 1, len(chunks))):
            if chunks[j]["source"] == chunks[i]["source"]:
                keep.add(j)
    return [chunks[j] for j in sorted(keep)]

def answer(question, hits, lang="English"):
    if not hits:
        return "I couldn't find this in the uploaded documents."
    context = "\n\n".join(f"[{h['source']}, page {h['page']}]\n{h['text']}" for h in hits)
    prompt = (
        f"Reply in {lang}, formatted in Markdown: a one-line summary first, then short bullet points "
        "with the key terms in **bold**. End every bullet with its citation like [file, page N]. "
        "Answer ONLY from the context below. If the context covers only part of the question, "
        "or a list may continue in other sections, say so clearly. "
        "If the answer is not in the context, say you couldn't find it.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    return ask(prompt)

def to_english(question, lang="English"):
    if lang == "English" and question.isascii():
        return question
    return ask("Translate to English. If it is already English, return it unchanged. Output only the text:\n" + question)