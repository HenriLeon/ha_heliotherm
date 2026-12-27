"""Display text only. Never use these terms for wire identity or entity IDs."""

LANGUAGE = "native_parameter_language"
LANGUAGES = {"de": "Deutsch", "en": "English"}

# Brötje BSW NEO 8–20, 7709620-05, chapter 9. The firmware's raw
# MKR party labels say RLT, while the menu diagram says VLT.
GERMAN_MENU = {
    13: "Betriebsart",
    49: "Einschaltverz.",
    50: "Nachl. Zeit",
    51: "Schaltuhr",
    69: "Heizkreis – Raum-Solltemperatur",
    71: "Heizkreis – Aufheiztemp.",
    72: "Heizkreis – Absenktemp.",
    76: "Heizgrenze",
    80: "RL Soll 18 °C",
    81: "RL Soll 0 °C",
    82: "RL Soll −15 °C",
    83: "WW Norm",
    84: "Hys. Norm",
    85: "WW Min",
    86: "Hys. Min",
    199: "MKR1 Aktiviert",
    222: "MKR2 Aktiviert",
    339: "GW 2. Stufe",
    347: "WW Max",
    249: "Party – RLT min",
    250: "Party M1 – VL_T min",
    251: "Party M2 – VLT min",
}
for circuit, base in ((1, 200), (2, 223)):
    for offset, term in ((0, "Raum-Solltemperatur"), (2, "Aufheiztemp."),
                         (3, "Absenktemp."), (21, "Betriebsart")):
        GERMAN_MENU[base + offset] = f"Mischer {circuit} – {term}"


ENGLISH_MENU = {
    49: "DHW circulation start delay",
    50: "DHW circulation overrun time",
    51: "DHW circulation timer",
    80: "Return target at 18 °C",
    81: "Return target at 0 °C",
    82: "Return target at −15 °C",
    250: "Mixing circuit 1 party minimum flow temperature",
    251: "Mixing circuit 2 party minimum flow temperature",
}


def language(data):
    """Persist the choice per native entry, independent of server and profile."""
    selected = data.get(LANGUAGE)
    if selected in LANGUAGES:
        return selected
    return "en"


def term(kind, number, en, de, lang):
    if lang == "de":
        return GERMAN_MENU.get(number, de) if kind == "SP" else de
    return ENGLISH_MENU.get(number, en) if kind == "SP" else en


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
