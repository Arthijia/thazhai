import streamlit as st
from rag import read_pdf

st.title("Thazhai")
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
for f in files:
    pages = read_pdf(f)
    st.write(f.name, "-", len(pages), "pages")
    st.write(pages[0]["text"][:300])