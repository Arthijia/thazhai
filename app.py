import streamlit as st
from rag import read_pdf, make_chunks, search

st.title("Thazhai")
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
question = st.text_input("Ask a question")
if files and question:
    pages = [p for f in files for p in read_pdf(f)]
    for c in search(make_chunks(pages), question):
        st.write(f"**{c['source']} - page {c['page']}**")
        st.write(c["text"])