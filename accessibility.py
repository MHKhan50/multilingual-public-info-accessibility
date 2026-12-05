"""Offline phrasebook drafting and content-preservation checks."""
import re

PHRASEBOOK = {
    "ur": {
        "Please follow official instructions.": "براہِ کرم سرکاری ہدایات پر عمل کریں۔",
        "Keep your family together.": "اپنے خاندان کو ساتھ رکھیں۔",
        "For help, contact the local humanitarian organisation.": "مدد کے لیے مقامی انسانی امدادی ادارے سے رابطہ کریں۔",
        "This information may change.": "یہ معلومات تبدیل ہو سکتی ہیں۔",
    },
    "es": {
        "Please follow official instructions.": "Siga las instrucciones oficiales.",
        "Keep your family together.": "Mantenga a su familia unida.",
        "For help, contact the local humanitarian organisation.": "Para obtener ayuda, contacte con la organización humanitaria local.",
        "This information may change.": "Esta información puede cambiar.",
    },
}

def simplify_english(text):
    # Conservative sentence splitting; no claims are added or removed intentionally.
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return "\n".join(s.strip() for s in sentences if s.strip())

def draft_phrasebook_translation(text, language):
    if language not in PHRASEBOOK:
        raise ValueError("Supported draft languages: ur, es.")
    entries = PHRASEBOOK[language]
    translated, unsupported = [], []
    for sentence in re.split(r'(?<=[.!?])\s+', text.strip()):
        if not sentence:
            continue
        if sentence in entries:
            translated.append(entries[sentence])
        else:
            translated.append("[HUMAN TRANSLATION REQUIRED] " + sentence)
            unsupported.append(sentence)
    return {"draft": " ".join(translated), "unsupported_sentences": unsupported,
            "review_required": bool(unsupported)}

def preservation_check(source, draft):
    patterns = {
        "numbers": r'\b\d+(?:[.,:/-]\d+)*%?\b',
        "urls": r'https?://\S+',
        "dates": r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
    }
    missing = {}
    for label, pattern in patterns.items():
        original = set(re.findall(pattern, source))
        output = set(re.findall(pattern, draft))
        absent = sorted(original - output)
        if absent:
            missing[label] = absent
    return {"missing_items": missing, "review_required": bool(missing)}
