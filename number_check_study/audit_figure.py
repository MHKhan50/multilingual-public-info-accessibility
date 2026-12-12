"""Figure: what the flags of the normalised check are, from a hand audit of up to 40 flagged pairs per language."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

T = pd.read_csv("number_check_study/results/audit_summary.csv")
cats = [("E", "Number dropped or changed in a real translation", "#d62728"),
        ("A", "Misaligned or cut-off pair", "#9e9e9e"),
        ("B", "Number written in words or converted", "#7cc47c"),
        ("C", "Format the check misreads", "#f2c12e"),
        ("D", "Extra number added in translation", "#1f5fbf")]
x = np.arange(len(T)); bottom = np.zeros(len(T))
fig, ax = plt.subplots(figsize=(10, 4.4))
for c, lab, col in cats:
    ax.bar(x, T[c], 0.62, bottom=bottom, color=col, label=lab, edgecolor="white")
    bottom += T[c].to_numpy()
ax.set_xticks(x); ax.set_xticklabels([f"{g}\n(n={n})" for g, n in zip(T.lang, T.audited)])
ax.set_ylabel("Share of audited flags"); ax.set_ylim(0, 1)
ax.set_title("What a normalised number check flags on OPUS-100 human translations")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=8, bbox_to_anchor=(1.01, 1), loc="upper left")
fig.tight_layout(); fig.savefig("number_check_study/results/audit.png", dpi=160)
