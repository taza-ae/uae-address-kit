"""Place names in ordinary Arabic spelling.

Official registers type fast: ه stands for ة, ى for ي, and the hamza of أ is left out ("الكرامه",
"الخليج التجارى", "البرشاء الاولى"). A form should show and print what an editor would write. The
register's own spelling is kept in the column `ar_source`, and a search finds a name in either.
"""

WORDS = {
    "الاولى": "الأولى", "الاول": "الأول", "ابو": "أبو", "ام": "أم", "راس": "رأس", "اوف": "أوف",
    "ارابيا": "أرابيا", "ستي": "سيتي", "هيليز": "هيلز", "على": "علي",
}
KEEP = {  # final ه or ى that belongs to the word
    "نزوه", "مرسى", "طوى", "المصلى", "الأولى", "الوسطى",
}


def ordinary(text):
    """'القوز الصناعيه الاولى' -> 'القوز الصناعية الأولى'."""
    out = []
    for w in text.split():
        w = WORDS.get(w, w)
        if w not in KEEP:
            if w.endswith("ه"):
                w = w[:-1] + "ة"
            elif w.endswith("ى"):
                w = w[:-1] + "ي"
        out.append(w)
    return " ".join(out)
