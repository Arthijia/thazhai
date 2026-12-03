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

def expand(question):
    try:
        return question + " " + ask(
            "List 12 keywords or short phrases that statutes and treaties would use to answer this "
            "question (for example: not an invention, not patentable, prior informed consent, "
            "traditional knowledge, exclusion). One line, comma separated, no explanation.\n" + question)
    except Exception:
        return question

def search(chunks, query, per_doc=3, nxt=2):
    texts = [c["text"] for c in chunks]
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
    matrix = vec.fit_transform(texts + [query])
    scores = cosine_similarity(matrix[-1], matrix[:-1])[0]
    keep = set()
    for s in {c["source"] for c in chunks}:
        idx = [i for i, c in enumerate(chunks) if c["source"] == s and scores[i] > 0]
        idx.sort(key=lambda i: scores[i], reverse=True)
        for i in idx[:per_doc]:
            for j in range(max(i - 1, 0), min(i + nxt + 1, len(chunks))):
                if chunks[j]["source"] == s:
                    keep.add(j)
    return [chunks[j] for j in sorted(keep)]

def answer(question, hits, lang="English"):
    if not hits:
        return "I couldn't find this in the uploaded documents."
    context = "\n\n".join(f"[{h['source']}, page {h['page']}]\n{h['text']}" for h in hits)
    prompt = (
        f"Reply in {lang}, formatted in Markdown. You are a careful legal research assistant. "
        "Rules: (1) Use ONLY the context below. (2) Stay as close as possible to the exact wording of the "
        "provisions; never add your own conclusion, generalisation or advice. (3) Begin with one neutral "
        "sentence saying what the cited provisions say, using words like 'provides', 'states' or 'requires', "
        "and never words like 'generally', 'usually' or 'always'. (4) Then give short bullet points with key "
        "terms in **bold**, each ending with its citation like [file, page N]. (5) If the context covers only "
        "part of the question, answer that part and name the part not covered. (6) If a list may continue in "
        "other sections, say so. (7) If nothing relevant is in the context, say you couldn't find it.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    return ask(prompt)

def to_english(question, lang="English"):
    if lang == "English" and question.isascii():
        return question
    return ask("Translate to English. If it is already English, return it unchanged. Output only the text:\n" + question)