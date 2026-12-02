import glob, os
import streamlit as st
from pypdf import PdfReader

@st.cache_data
def load_library():
    pages = []
    for path in glob.glob("docs/*/*.pdf"):
        region = os.path.basename(os.path.dirname(path)).title()
        name = os.path.basename(path)
        for i, page in enumerate(PdfReader(path).pages, start=1):
            pages.append({"source": name, "page": i, "text": page.extract_text() or "", "region": region})
    return pages