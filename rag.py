from pypdf import PdfReader

def read_pdf(file):
    reader = PdfReader(file)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append({"source": file.name, "page": i, "text": text})
    return pages