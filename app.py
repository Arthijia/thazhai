import streamlit as st
from rag import read_pdf, make_chunks, search, answer

st.title("Thazhai")
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
question = st.text_input("Ask a question")
if files and question:
    pages = [p for f in files for p in read_pdf(f)]
    hits = search(make_chunks(pages), question)
    st.write(answer(question, hits))
    with st.expander("Sources"):
        for h in hits:
            st.write(f"**{h['source']} - page {h['page']}**")
            st.write(h["text"])

            