# Multilingual Public Information Accessibility

**Can a public-information notice be turned into plain language and draft translations without losing or changing a
single fact (numbers, dates, links, organisation names), with anything uncertain flagged for a human?**

Version `0.1.0` (prototype) · Python 3.9+ · offline

## What works in v0.1
- Plain-language restructuring of English notices into one sentence per line. No content is added or removed.
- Draft translation into **Urdu** and **Spanish** from a reviewed phrasebook. Any sentence the phrasebook does not
  cover is left untranslated and flagged for review, never guessed.
- **Preservation checks:** every number, date, URL and named organisation in the source must appear in the draft;
  anything missing is reported.
- JSON export of source, draft and checks, a small web app (`app.py`, Streamlit) and 3 tests.

This is a prototype, not a translation engine. Emergency instructions must always be reviewed by qualified people.

## Next (v0.2)
- Replace the phrasebook with local machine-translation models.
- Keep the preservation checks as a gate in code.
- Measure how often the gate catches altered numbers and dates on a set of real public notices in English, Urdu and
  Spanish.

## Run
```bash
pip install -r requirements.txt
python3 -m pytest -q
streamlit run app.py
```

## Licence and citation
MIT. See `CITATION.cff`.
