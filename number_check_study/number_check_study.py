"""Does a number-preservation check work across scripts?

A translated public notice must keep every number, date and amount. A common safeguard compares the numbers in
the source with the numbers in the translation. Many languages write digits in their own script: Urdu and
Persian use ۰-۹, Arabic ٠-٩, Hindi ०-९, Bengali ০-৯, and use other group separators. This study measures how
three versions of the check behave on real human translations.

Data: OPUS-100 test sets (Zhang et al., 2020), 2,000 English sentence pairs per language, from the
Helsinki-NLP/opus-100 dataset. Only pairs whose English side contains a number are used.

Checks (flag = the multiset of numbers differs between source and translation):
  ascii       numbers written with 0-9 only (what a quick regex finds)
  unicode     any Unicode digit, compared as written
  normalised  any Unicode digit, mapped to 0-9, group separators removed
On human translations a flag is either a false alarm or a real omission in the data. To measure misses, one digit
of one number in each pair that passes the normalised check is changed (in the script it was written in), and we
count how often each check flags the corrupted pair.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from collections import Counter

import numpy as np

LANGS = ("ur", "ar", "fa", "hi", "bn", "fr", "de")
SEED = 0
ASCII_NUM = re.compile(r"[0-9]+(?:[.,][0-9]+)*")
UNI_NUM = re.compile(r"\d+(?:[.,٫٬،'’]\d+)*")


def ascii_numbers(s: str) -> Counter:
    return Counter(ASCII_NUM.findall(s))


def unicode_numbers(s: str) -> Counter:
    return Counter(UNI_NUM.findall(s))


def normalise(tok: str) -> str:
    return "".join(str(unicodedata.digit(ch)) for ch in tok if unicodedata.category(ch) == "Nd")


def normalised_numbers(s: str) -> Counter:
    return Counter(normalise(t) for t in UNI_NUM.findall(s))


CHECKS = {"ascii": ascii_numbers, "unicode": unicode_numbers, "normalised": normalised_numbers}


def flags(src: str, tgt: str) -> dict:
    return {k: f(src) != f(tgt) for k, f in CHECKS.items()}


def script_of_digits(s: str) -> str:
    names = {unicodedata.name(ch).split(" DIGIT")[0] for ch in s if unicodedata.category(ch) == "Nd"}
    if not names:
        return "none"
    names = {("ASCII" if n == "DIGIT" or n.startswith("DIGIT") else n) for n in names}
    return "+".join(sorted(names))


def corrupt(tgt: str, rng) -> str | None:
    """Change one digit of one number, keeping the digit's script."""
    spans = [m.span() for m in UNI_NUM.finditer(tgt)]
    if not spans:
        return None
    a, b = spans[rng.integers(len(spans))]
    pos = [i for i in range(a, b) if unicodedata.category(tgt[i]) == "Nd"]
    i = int(rng.choice(pos))
    ch = tgt[i]
    d = unicodedata.digit(ch)
    zero = ord(ch) - d
    new = chr(zero + (d + 1 + int(rng.integers(9))) % 10)
    return tgt[:i] + new + tgt[i + 1 :]


def load_pairs(lang: str, split: str = "test"):
    from datasets import load_dataset

    last = None
    for cfg in (f"en-{lang}", f"{lang}-en"):
        try:
            d = load_dataset("Helsinki-NLP/opus-100", cfg, split=split)
            return [(x["translation"]["en"], x["translation"][lang]) for x in d]
        except Exception as e:  # noqa: BLE001
            last = e
    raise RuntimeError(f"could not load opus-100 for {lang}: {last}")


DUMP = 40


def analyse(pairs, lang: str, rng, out: str | None = None) -> dict:
    with_num = [(s, t) for s, t in pairs if ASCII_NUM.search(s)]
    flagged = []
    res = {"pairs": len(pairs), "pairs_with_numbers": len(with_num)}
    fl = {k: 0 for k in CHECKS}
    scripts = Counter()
    clean = []
    for s, t in with_num:
        f = flags(s, t)
        for k in CHECKS:
            fl[k] += f[k]
        scripts[script_of_digits(t)] += 1
        if not f["normalised"] and UNI_NUM.search(t):
            clean.append((s, t))
        if f["normalised"]:
            flagged.append(
                {
                    "lang": lang,
                    "source": s,
                    "target": t,
                    "source_numbers": " ".join(sorted(normalised_numbers(s).elements())),
                    "target_numbers": " ".join(sorted(normalised_numbers(t).elements())),
                }
            )
    n = max(1, len(with_num))
    res["flag_rate"] = {k: fl[k] / n for k in CHECKS}
    res["target_digit_scripts"] = dict(scripts.most_common())
    det = {k: 0 for k in CHECKS}
    m = 0
    for s, t in clean:
        c = corrupt(t, rng)
        if c is None or c == t:
            continue
        m += 1
        f = flags(s, c)
        for k in CHECKS:
            det[k] += f[k]
    if out and flagged:
        import pandas as pd

        k = min(DUMP, len(flagged))
        pick = rng.choice(len(flagged), size=k, replace=False)
        pd.DataFrame([flagged[i] for i in sorted(pick)]).to_csv(
            os.path.join(out, f"flagged_sample_{lang}.csv"), index=False
        )
    res["flagged_normalised"] = len(flagged)
    res["corrupted_pairs"] = m
    res["corruption_recall"] = {k: det[k] / m if m else float("nan") for k in CHECKS}
    print(
        f"{lang}: {len(with_num)} pairs with numbers; flag rate "
        + " ".join(f"{k} {v:.2f}" for k, v in res["flag_rate"].items())
        + f"; corrupted {m}, recall "
        + " ".join(f"{k} {v:.2f}" for k, v in res["corruption_recall"].items()),
        flush=True,
    )
    return res


def figure(res: dict, path: str):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    langs = list(res["languages"])
    col = {"ascii": "#1f5fbf", "unicode": "#f2c12e", "normalised": "#d62728"}
    lab = {"ascii": "0-9 only", "unicode": "Any digits, as written", "normalised": "Any digits, normalised"}
    x = np.arange(len(langs))
    w = 0.26
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [2, 1]})
    for i, k in enumerate(CHECKS):
        ax[0].bar(
            x + (i - 1) * w,
            [res["languages"][g]["flag_rate"][k] for g in langs],
            w,
            color=col[k],
            label=lab[k],
            edgecolor="white",
        )
    native = []
    for g in langs:
        sc = res["languages"][g]["target_digit_scripts"]
        tot = sum(sc.values()) or 1
        native.append(sum(v for s, v in sc.items() if s not in ("ASCII", "none")) / tot)
    ax[1].bar(x, native, 0.6, color="#7cc47c", edgecolor="white")
    ax[0].set_title("Human translations flagged by each check")
    ax[1].set_title("Translations writing digits in a native script")
    for a in ax:
        a.set_xticks(x)
        a.set_xticklabels(langs)
        a.set_ylim(0, 1)
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", alpha=0.3)
    ax[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=160)


def run(pairs_by_lang: dict, out: str) -> dict:
    os.makedirs(out, exist_ok=True)
    rng = np.random.default_rng(SEED)
    res = {"source": "Helsinki-NLP/opus-100 test", "languages": {}}
    for lang, pairs in pairs_by_lang.items():
        res["languages"][lang] = analyse(pairs, lang, rng, out)
    with open(os.path.join(out, "summary.json"), "w") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="number_check_study/results")
    ap.add_argument("--langs", nargs="+", default=list(LANGS))
    a = ap.parse_args()
    pairs = {}
    for g in a.langs:
        try:
            pairs[g] = load_pairs(g)
        except Exception as e:  # noqa: BLE001
            print("skip", g, e, flush=True)
    res = run(pairs, a.out)
    figure(res, os.path.join(a.out, "number_check.png"))


if __name__ == "__main__":
    main()
