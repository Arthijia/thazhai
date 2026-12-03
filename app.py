import streamlit as st
import styles
import library
import alerts
import locker
from rag import read_pdf, make_chunks, search, answer, to_english, expand

LANGS = ["English", "Hindi", "Tamil", "Telugu", "Malayalam", "Kannada", "Bengali", "Marathi",
         "Gujarati", "Punjabi", "Odia", "Assamese", "Urdu", "Nepali", "Sinhala", "Sanskrit",
         "French", "Spanish", "German", "Portuguese", "Italian", "Dutch", "Russian", "Ukrainian",
         "Polish", "Swedish", "Greek", "Turkish", "Arabic", "Persian", "Hebrew", "Swahili",
         "Chinese", "Japanese", "Korean", "Vietnamese", "Thai", "Indonesian", "Malay", "Other..."]

st.set_page_config(page_title="Thazhai", page_icon="🌿")
styles.apply()
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Lora:wght@400;600&display=swap');
[data-testid="stVerticalBlockBorderWrapper"] {background: rgba(27,58,42,.6); backdrop-filter: blur(12px);
  border: 1px solid #D9B27C66; border-radius: 20px; padding: 1rem 1.4rem; box-shadow: 0 8px 40px #000000aa;}
[data-testid="stVerticalBlockBorderWrapper"] p, [data-testid="stVerticalBlockBorderWrapper"] li {
  font-family: 'Lora', serif; font-size: 1.08rem; line-height: 1.85; color: #F3E6C8;}
[data-testid="stVerticalBlockBorderWrapper"] strong {color: #D9B27C;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def lib_chunks():
    return make_chunks(library.load_library())

def run_ask(region, files, question, lang):
    if not question.strip():
        st.warning("Type a question first.")
        return
    try:
        chunks = [c for c in lib_chunks() if region == "Both" or c["region"] == region]
        chunks += make_chunks([p for f in files for p in read_pdf(f)])
        if not chunks:
            st.warning("No documents found for this jurisdiction yet.")
            return
        q_en = to_english(question, lang)
        hits = search(chunks, expand(q_en))
        with st.spinner("Thinking..."):
            reply = answer(question, hits, lang)
    except Exception:
        st.error("Something went wrong. Check the PDF, or wait a minute if Gemini is busy.")
        return
    for name, msg in alerts.check(q_en):
        st.warning(f"**{name}:** {msg}")
    with st.container(border=True):
        st.markdown(reply)
    with st.expander("Sources"):
        for h in hits:
            st.write(f"**{h['source']} - page {h['page']}** ({h['region']})")
            st.write(h["text"])

def run_compare(question, lang):
    if not question.strip():
        st.warning("Type a question first.")
        return
    try:
        with st.spinner("Comparing India and International..."):
            ex = expand(to_english(question, lang))
            allc = lib_chunks()
            results = {}
            for reg in ("India", "International"):
                hits = search([c for c in allc if c["region"] == reg], ex)
                results[reg] = answer(question, hits, lang)
    except Exception:
        st.error("Something went wrong. Wait a minute if Gemini is busy.")
        return
    for reg, text in results.items():
        st.subheader(reg)
        with st.container(border=True):
            st.markdown(text)

tab_ask, tab_cmp, tab_lock = st.tabs(["Ask Thazhai", "Compare Regimes", "Invention Locker"])

with tab_ask:
    region = st.radio("Jurisdiction", ["India", "International", "Both"], horizontal=True)
    files = st.file_uploader("Add your own PDFs (optional)", type="pdf", accept_multiple_files=True)
    question = st.text_input("Ask a question")
    lang = st.selectbox("Answer language", LANGS)
    if lang == "Other...":
        lang = st.text_input("Type your language") or "English"
    if st.button("Ask"):
        run_ask(region, files, question, lang)

with tab_cmp:
    st.write("Ask once and see what Indian law and international instruments each say, one after the other.")
    cq = st.text_input("Question to compare", key="cq")
    clang = st.selectbox("Answer language", LANGS[:-1], key="cl")
    if st.button("Compare"):
        run_compare(cq, clang)

with tab_lock:
    st.write("Register an invention idea and get a tamper-evident SHA-256 fingerprint with a UTC timestamp. "
             "Your text is **not stored** anywhere. Keep the receipt safe.")
    title = st.text_input("Invention title", key="lt")
    desc = st.text_area("Describe your invention", key="ld", height=150)
    if st.button("Lock it"):
        if not title.strip() or not desc.strip():
            st.warning("Enter a title and a description.")
        else:
            rec = locker.lock(title, desc)
            receipt = (f"Thazhai Invention Receipt\nTitle: {rec['title']}\n"
                       f"Locked at: {rec['time']}\nSHA-256: {rec['hash']}\n")
            st.success("Locked. Download and keep this receipt.")
            st.code(receipt)
            st.download_button("Download receipt", receipt, file_name="thazhai_receipt.txt")
    st.subheader("Verify a receipt")
    v_title = st.text_input("Title", key="vt")
    v_desc = st.text_area("Description", key="vd", height=120)
    v_hash = st.text_input("SHA-256 from the receipt", key="vh")
    if st.button("Verify"):
        if locker.make_hash(v_title, v_desc) == (v_hash.split() or [""])[-1].lower():
            st.success("Match: this is exactly what was locked.")
        else:
            st.error("No match: the title or text differs from what was locked.")

st.caption("Thazhai helps you find and understand provisions in official documents. "
           "Every answer is cited to the page, so you can check it against the source. "
           "It guides your research and does not replace expert advice. "
           "For filing, compliance or any final decision, please consult a registered "
           "patent attorney or an AYUSH regulatory expert.")