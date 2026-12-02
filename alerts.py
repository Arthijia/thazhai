RULES = [
    ("TKDL / prior art", ["traditional", "tkdl", "ayurvedic formulation", "classical"],
     "This may overlap with documented traditional knowledge. Check prior art before filing."),
    ("ABS approval", ["herb", "medicinal plant", "biological resource", "genetic resource", "biodiversity"],
     "Using biological resources may need Access and Benefit Sharing approval under the Biological Diversity Act, 2002."),
    ("Biopiracy / cross-border", ["export", "foreign", "abroad", "overseas", "international"],
     "Cross-border use: check origin-disclosure and benefit-sharing rules before filing or exporting."),
]

def check(text):
    t = text.lower()
    return [(name, msg) for name, words, msg in RULES if any(w in t for w in words)]