from llm import ask
from rag import search, to_english

STEPS = [
    ("1. Patentability exclusions (Patents Act, 1970)", "Patents_Act",
     "not an invention not patentable traditional knowledge plants and animals method of treatment mere discovery"),
    ("2. Biodiversity approval (Biological Diversity Act, 2002)", "Biological_Diversity",
     "prior approval National Biodiversity Authority biological resource intellectual property right benefit sharing"),
    ("3. Access and benefit sharing (Nagoya Protocol)", "Nagoya",
     "prior informed consent mutually agreed terms genetic resources traditional knowledge benefit-sharing"),
    ("4. Disclosure of origin (WIPO GRATK Treaty)", "WIPO",
     "disclose source origin genetic resources traditional knowledge patent application"),
]

def run(chunks, description, lang="English"):
    desc = description if description.isascii() else to_english(description)
    parts = []
    for title, key, words in STEPS:
        sub = [c for c in chunks if key in c["source"]]
        hits = search(sub, words + " " + desc, per_doc=2, nxt=2) if sub else []
        ctx = "\n".join(f"[{h['source']}, page {h['page']}]\n{h['text']}" for h in hits) or "(document not available)"
        parts.append(f"### {title}\n{ctx}")
    prompt = (
        f"Reply in {lang}, in Markdown. You are a careful legal research assistant preparing a checklist, "
        f"not giving legal advice.\nInvention: {desc}\n\n"
        "For each of the four checkpoints below, use ONLY its own context. Write the checkpoint title as a heading, "
        "then a line 'Status: ' followed by exactly one of: Likely relevant / May be relevant / "
        "Not covered in the provided documents. Then 1-3 short bullets that follow the provisions' own wording, "
        "each ending with its citation like [file, page N]. Never say the invention is or is not patentable, "
        "never give advice, and never use words like 'generally' or 'usually'. If a checkpoint's context is "
        "'(document not available)', its status is 'Not covered in the provided documents'. "
        "End with a short 'Next steps to verify' list of 3 bullets naming which official text to read.\n\n"
        + "\n\n".join(parts)
    )
    return ask(prompt)