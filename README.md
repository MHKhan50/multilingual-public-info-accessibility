# Multilingual Public Information Accessibility

[![CI](https://github.com/MHKhan50/multilingual-public-info-accessibility/actions/workflows/ci.yml/badge.svg)](https://github.com/MHKhan50/multilingual-public-info-accessibility/actions/workflows/ci.yml)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25133940.svg)](https://doi.org/10.5281/zenodo.25133940)

**Can a public-information notice be turned into plain language and draft translations without losing or changing a
single number, date or link, with anything uncertain flagged for a human?**

Version `0.1.0` (prototype) · Python 3.9+ · offline

**Main finding (real data):** Normalising digits matters where translators use their own digits.

## Real-data study: does a number-preservation check work across scripts?

A translated public notice must keep every number. A common safeguard compares the numbers in the source with the
numbers in the translation. `number_check_study/number_check_study.py` tests three versions of that check on the
OPUS-100 test sets (Zhang et al., 2020; 2,000 English pairs per language, loaded from `Helsinki-NLP/opus-100`):
numbers written with 0-9 only, any Unicode digits as written, and any digits mapped to 0-9 with group separators
removed (normalised). Only pairs whose English side contains a number are used. Then up to 40 pairs flagged by the
normalised check in each language were read by hand and sorted into five kinds (labels in
`number_check_study/results/audit/`).

| Lang | Pairs with numbers | Flagged, 0-9 only | Flagged, normalised | Audited | Misaligned or cut-off | Written in words or converted | Format misread | Extra number added | Real drop or change |
|---|---|---|---|---|---|---|---|---|---|
| ur | 47 | 72% | 66% | 31 | 55% | 26% | 0% | 0% | 19% |
| ar | 182 | 46% | 44% | 40 | 8% | 30% | 18% | 38% | 8% |
| fa | 48 | 54% | 46% | 22 | 36% | 41% | 5% | 0% | 18% |
| hi | 76 | 20% | 18% | 14 | 50% | 7% | 0% | 14% | 29% |
| bn | 178 | 95% | 37% | 40 | 32% | 20% | 8% | 5% | 35% |
| fr | 438 | 30% | 27% | 40 | 30% | 28% | 15% | 12% | 15% |
| de | 671 | 55% | 54% | 40 | 80% | 2% | 10% | 0% | 8% |

![Flag rates](number_check_study/results/number_check.png)
![Audit](number_check_study/results/audit.png)

Findings:

1. **Normalising digits matters where translators use their own digits.** In this data that is mainly Bengali
   (76% of pairs use Bengali digits): normalising cuts its flag rate from 95% to 37%. Urdu, Arabic, Persian and Hindi
   translations here mostly use 0-9, so normalisation changes little for them.
2. **Most remaining flags are not translation errors.** Across 227 audited flags, 41% come from misaligned or
   cut-off pairs in the corpus, 22% from numbers written in words or converted (12 -> "twelve", $2,500 -> 1 lakh
   rupees, 4:00 p.m. -> 16h), 9% from formats the check misreads (327,500 -> 500 327; 3.1.6 -> 3-1-6) and 11% from
   numbers the translation adds (paragraph numbers, footnotes). Only 18% are numbers dropped or changed in a real
   translation, among them changed years (13/11/12 -> 13/11/13) and a changed count (17 years -> 15 years).
3. **A usable check needs number words and formats, not only digits.** Without them, a reviewer working from the
   flags of a digit-only check would spend most of the time on false alarms. Estimated real-error rates among pairs
   with numbers (flag rate x audited share of real errors) range from 3% (Arabic) to 13% (Urdu, Bengali).
4. **OPUS-100 is a poor yardstick for this check.** In German, 80% of the audited flags come from pairs that are not
   translations of each other (crawled web pages), so flag rates on this corpus overstate both false alarms and
   errors.

Limits: one annotator (the author), up to 40 audited flags per language (14-40), no second rater; the corruption test
in the script (changing one digit) was caught by every version of the check and is not informative. Kaggle CPU
notebooks: `notebooks/number_check_cpu.ipynb`, `notebooks/number_check_audit_cpu.ipynb`.

## Prototype (v0.1)
- Plain-language restructuring of English notices into one sentence per line. No content is added or removed.
- Draft translation into **Urdu** and **Spanish** from a reviewed phrasebook. Any sentence the phrasebook does not
  cover is left untranslated and flagged for review, never guessed.
- **Preservation checks:** every number, date and URL in the source must appear in the draft; anything missing is
  reported. Checking organisation names is planned.
- JSON export of source, draft and checks, a small web app (`app.py`, Streamlit) and 3 tests.

This is a prototype, not a translation engine. Emergency instructions must always be reviewed by qualified people.

## Run
```bash
pip install -r requirements.txt
python3 -m pytest -q
streamlit run app.py
```

## Limitations

- **Real-data study:** One annotator (the author), up to 40 audited flags per language (14-40), no second rater; the corruption test in the script (changing one digit) was caught by every version of the check and is not informative.

## Roadmap

- Replace the phrasebook with local machine-translation models.
- Keep the preservation checks as a gate in code.
- Measure how often the gate catches altered numbers and dates on a set of real public notices in English, Urdu and
  Spanish.

## Development

```bash
make install   # dependencies
make test      # unit tests
make lint      # ruff lint and format check
make run       # open the app at http://localhost:8501
make docker    # build and run the container
```

Every push runs lint and tests on Python 3.10 and 3.12 (GitHub Actions).

## Licence and citation
MIT. See `CITATION.cff`.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
