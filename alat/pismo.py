"""Preslovljavanje srpskog: ćirilica <-> latinica."""

C2L = {
    "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Ђ": "Đ", "Е": "E", "Ж": "Ž", "З": "Z", "И": "I",
    "Ј": "J", "К": "K", "Л": "L", "Љ": "Lj", "М": "M", "Н": "N", "Њ": "Nj", "О": "O", "П": "P", "Р": "R",
    "С": "S", "Т": "T", "Ћ": "Ć", "У": "U", "Ф": "F", "Х": "H", "Ц": "C", "Ч": "Č", "Џ": "Dž", "Ш": "Š",
}
C2L.update({k.lower(): v.lower() for k, v in C2L.items()})

L2C_DIGRAPH = {"Lj": "Љ", "LJ": "Љ", "lj": "љ", "Nj": "Њ", "NJ": "Њ", "nj": "њ", "Dž": "Џ", "DŽ": "Џ", "dž": "џ"}
L2C = {v: k for k, v in C2L.items() if len(v) == 1}


def u_latinicu(text):
    out = []
    for i, ch in enumerate(text):
        r = C2L.get(ch, ch)
        # "ЉУБАВ" -> "LJUBAV", a ne "LjUBAV"
        if len(r) == 2 and ch.isupper():
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt.isupper():
                r = r.upper()
        out.append(r)
    return "".join(out)


def u_cirilicu(text):
    out, i = [], 0
    while i < len(text):
        two = text[i:i + 2]
        if two in L2C_DIGRAPH:
            out.append(L2C_DIGRAPH[two])
            i += 2
            continue
        out.append(L2C.get(text[i], text[i]))
        i += 1
    return "".join(out)


def preslovi(text, pismo):
    if pismo in ("latinica", "latin", "lat"):
        return u_latinicu(text)
    if pismo in ("cirilica", "ćirilica", "cyrillic", "cir"):
        return u_cirilicu(text)
    return text
