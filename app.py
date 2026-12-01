import streamlit as st
import styles
from rag import read_pdf, make_chunks, search, answer, to_english

LANGS = ["English", "Hindi", "Tamil", "Telugu", "Malayalam", "Kannada", "Bengali", "Marathi",
         "Gujarati", "Punjabi", "Odia", "Assamese", "Urdu", "Nepali", "Sinhala", "Sanskrit",
         "French", "Spanish", "German", "Portuguese", "Italian", "Dutch", "Russian", "Ukrainian",
         "Polish", "Swedish", "Greek", "Turkish", "Arabic", "Persian", "Hebrew", "Swahili",
         "Chinese", "Japanese", "Korean", "Vietnamese", "Thai", "Indonesian", "Malay", "Other..."]

st.set_page_config(page_title="Thazhai", page_icon="🌿")
styles.apply()
files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
question = st.text_input("Ask a question")
lang = st.selectbox("Answer language", LANGS)
if lang == "Other...":
    lang = st.text_input("Type your language") or "English"
if st.button("Ask"):
    if not files or not question.strip():
        st.warning("Upload a PDF and type a question first.")
        st.stop()
    try:
        pages = [p for f in files for p in read_pdf(f)]
        chunks = make_chunks(pages)
        if not chunks:
            st.warning("No readable text found. The PDF may be scanned or blank.")
            st.stop()
        hits = search(chunks, to_english(question, lang))
        with st.spinner("Thinking..."):
            st.write(answer(question, hits, lang))
    except Exception:
        st.error("Something went wrong. Check the PDF, or wait a minute if Gemini is busy.")
        st.stop()
    with st.expander("Sources"):
        for h in hits:
            st.write(f"**{h['source']} - page {h['page']}**")
            st.write(h["text"])