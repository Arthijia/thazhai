import streamlit as st
from rag import read_pdf, make_chunks, search, answer, to_english

st.title("Thazhai")
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
question = st.text_input("Ask a question")
lang = st.selectbox("Answer language", ["English", "Tamil", "Hindi"])
if st.button("Ask") and files and question:
    pages = [p for f in files for p in read_pdf(f)]
    hits = search(make_chunks(pages), to_english(question))
    try:
        with st.spinner("Thinking..."):
            st.write(answer(question, hits, lang))
    except Exception:
        st.error("Gemini is busy or the limit was reached. Wait a minute and try again.")
    with st.expander("Sources"):
        for h in hits:
            st.write(f"**{h['source']} - page {h['page']}**")
            st.write(h["text"])