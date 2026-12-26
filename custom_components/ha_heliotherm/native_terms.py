"""Display text only. Never use these terms for wire identity or entity IDs."""

LANGUAGE = "native_parameter_language"
LANGUAGES = {"de": "Deutsch", "en": "English"}

# Brötje BSW NEO 8–20, 7709620-05, chapter 9. The firmware's raw
# MKR party labels say RLT, while the menu diagram says VLT.
GERMAN_MENU = {
    13: "Betriebsart",
    49: "WW Zirkulation – Einschaltverzögerung",
    50: "WW Zirkulation – Nachlaufzeit",
    51: "WW Zirkulation – Schaltuhr",
    69: "Heizkreis – Raum-Solltemperatur",
    71: "Heizkreis – Aufheiztemp.",
    72: "Heizkreis – Absenktemp.",
    83: "WW Norm",
    85: "WW Min",
    249: "Party – RLT min",
    250: "Party M1 – VLT min",
    251: "Party M2 – VLT min",
}
for circuit, base in ((1, 200), (2, 223)):
    for offset, term in ((0, "Raum-Solltemperatur"), (2, "Aufheiztemp."),
                         (3, "Absenktemp."), (21, "Betriebsart")):
        GERMAN_MENU[base + offset] = f"Mischer {circuit} – {term}"


def language(data, server_language="en"):
    """HA entity names are shared. Use the server language until explicitly set."""
    selected = data.get(LANGUAGE)
    if selected in LANGUAGES:
        return selected
    return "de" if str(server_language).lower().split("-")[0] == "de" else "en"


def term(kind, number, en, de, lang):
    if lang == "de":
        return GERMAN_MENU.get(number, de) if kind == "SP" else de
    return en


def display(parameter, hub, role=""):
    """Keep the compact native address at the end for every presentation."""
    lang = getattr(hub, "parameter_language", "en")
    text = term(parameter.kind, parameter.number, parameter.label,
                getattr(parameter, "label_de", "") or parameter.name, lang)
    if role == "description":
        text += " – Beschreibung" if lang == "de" else " description"
    elif role == "preview":
        text += " – Vorschau" if lang == "de" else " control preview"
    return f"{text} ({parameter.kind}{parameter.number})"
