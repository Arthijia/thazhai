import streamlit as st
import styles
import library
import alerts
import locker
import pathway
from rag import read_pdf, make_chunks, search, answer, to_english, expand

LANGS = ["English", "Hindi", "Tamil", "Telugu", "Malayalam", "Kannada", "Bengali", "Marathi",
         "Gujarati", "Punjabi", "Odia", "Assamese", "Urdu", "Nepali", "Sinhala", "Sanskrit",
         "French", "Spanish", "German", "Portuguese", "Italian", "Dutch", "Russian", "Ukrainian",
         "Polish", "Swedish", "Greek", "Turkish", "Arabic", "Persian", "Hebrew", "Swahili",
         "Chinese", "Japanese", "Korean", "Vietnamese", "Thai", "Indonesian", "Malay", "Other..."]

EXAMPLES = {
    "What is not an invention?": "Which things are not considered inventions?",
    "Approval for herbal patents?": "Do I need approval from the National Biodiversity Authority before applying for a patent based on a biological resource?",
    "Nagoya and traditional knowledge": "What does the Nagoya Protocol say about traditional knowledge associated with genetic resources?",
}

CARDS = [
    ("🔎", "Ask Thazhai", "Ask any question and get an answer cited to the page."),
    ("⚖️", "Compare Regimes", "See Indian law and international treaties on one question."),
    ("🧭", "Pathway Check", "Describe your invention and get a cited four-step checklist."),
    ("🔐", "Invention Locker", "Fingerprint your idea with a SHA-256 hash and timestamp."),
]

st.set_page_config(page_title="Thazhai", page_icon="assets/emblem.png", layout="wide")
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

def set_q(text):
    st.session_state["q"] = text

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
    st.toast("Answer ready", icon="🌿")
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
    st.toast("Comparison ready", icon="🌿")
    for reg, text in results.items():
        st.subheader(reg)
        with st.container(border=True):
            st.markdown(text)

@st.dialog("Ask Thazhai", width="large")
def ask_dialog():
    region = st.radio("Jurisdiction", ["India", "International", "Both"], horizontal=True)
    files = st.file_uploader("Add your own PDFs (optional)", type="pdf", accept_multiple_files=True)
    st.caption("Try an example:")
    for col, (label, full) in zip(st.columns(3), EXAMPLES.items()):
        col.button(label, key="ex_" + label, on_click=set_q, args=(full,))
    question = st.text_input("Ask a question", key="q")
    lang = st.selectbox("Answer language", LANGS)
    if lang == "Other...":
        lang = st.text_input("Type your language") or "English"
    if st.button("Ask"):
        run_ask(region, files, question, lang)

@st.dialog("Compare Regimes", width="large")
def compare_dialog():
    st.write("Ask once and see what Indian law and international instruments each say, one after the other.")
    cq = st.text_input("Question to compare", key="cq")
    clang = st.selectbox("Answer language", LANGS[:-1], key="cl")
    if st.button("Compare"):
        run_compare(cq, clang)

@st.dialog("Pathway Check", width="large")
def pathway_dialog():
    st.write("Describe your invention or formulation. Thazhai checks it against four checkpoints "
             "(Patents Act, Biological Diversity Act, Nagoya Protocol, WIPO treaty) and gives a cited checklist.")
    ptitle = st.text_input("Invention title", key="pt")
    pdesc = st.text_area("Describe it: what it is, plants or ingredients used, whether it comes from "
                         "traditional knowledge, and where it will be used or sold", key="pd", height=150)
    plang = st.selectbox("Report language", LANGS[:-1], key="pl")
    if st.button("Run Pathway Check"):
        if not ptitle.strip() or not pdesc.strip():
            st.warning("Enter a title and a description.")
        else:
            try:
                with st.spinner("Checking four legal checkpoints..."):
                    st.session_state["pw"] = pathway.run(lib_chunks(), pdesc, plang)
                    st.session_state["pw_in"] = (ptitle, pdesc)
                st.toast("Pathway report ready", icon="🌿")
            except Exception:
                st.error("Something went wrong. Wait a minute if Gemini is busy.")
    if "pw" in st.session_state:
        with st.container(border=True):
            st.markdown(st.session_state["pw"])
        st.download_button("Download report", st.session_state["pw"], file_name="thazhai_pathway_report.md")
        if st.button("Lock this invention idea"):
            t, d = st.session_state["pw_in"]
            rec = locker.lock(t, d)
            st.success("Locked. Keep this receipt.")
            st.code(f"Title: {rec['title']}\nLocked at: {rec['time']}\nSHA-256: {rec['hash']}\n")

@st.dialog("Invention Locker", width="large")
def locker_dialog():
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

st.markdown('<div class="pick">Choose where to begin</div>', unsafe_allow_html=True)
DIALOGS = [ask_dialog, compare_dialog, pathway_dialog, locker_dialog]
clicked = None
for i, (col, (icon, title, text)) in enumerate(zip(st.columns(4), CARDS)):
    with col:
        st.markdown(f'<div class="rv"><div class="fl" style="animation-delay:-{i * 1.5}s"><div class="card">'
                    f'<div class="ic">{icon}</div><h4>{title}</h4><p>{text}</p></div></div></div>',
                    unsafe_allow_html=True)
        if st.button("Open", key=f"open{i}", use_container_width=True):
            clicked = i
if clicked is not None:
    DIALOGS[clicked]()

st.caption("Thazhai helps you find and understand provisions in official documents. "
           "Every answer is cited to the page, so you can check it against the source. "
           "It guides your research and does not replace expert advice. "
           "For filing, compliance or any final decision, please consult a registered "
           "patent attorney or an AYUSH regulatory expert.")