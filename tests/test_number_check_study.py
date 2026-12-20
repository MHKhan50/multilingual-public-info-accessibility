import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "number_check_study"))
import number_check_study as nc  # noqa: E402


def test_normalised_handles_native_digits():
    src = "The office opens at 9 and closes at 17; fee 1,500 rupees."
    ur = "دفتر ۹ بجے کھلتا ہے اور ۱۷ بجے بند ہوتا ہے؛ فیس ۱٬۵۰۰ روپے۔"
    f = nc.flags(src, ur)
    assert f["ascii"] and f["unicode"] and not f["normalised"]
    hi = "कार्यालय ९ बजे खुलता है और १७ बजे बंद होता है; शुल्क १,५०० रुपये।"
    assert not nc.flags(src, hi)["normalised"]


def test_missing_number_is_flagged():
    assert nc.flags("Call 999 or 112.", "Appelez le 999.")["normalised"]


def test_corrupt_keeps_script():
    rng = np.random.default_rng(0)
    c = nc.corrupt("فیس ۱۵ روپے", rng)
    assert c != "فیس ۱۵ روپے" and nc.script_of_digits(c) == "EXTENDED ARABIC-INDIC"
    assert nc.flags("fee 15", c)["normalised"]


def test_run(tmp_path):
    pairs = {
        "ur": [("Room 12 at 3 pm", "کمرہ ۱۲، ۳ بجے"), ("Hello", "سلام"), ("Gate 7", "گیٹ 7")],
        "fr": [("Room 12 at 3 pm", "Salle 12 à 15 h"), ("Gate 7", "Porte 7")],
    }
    res = nc.run(pairs, str(tmp_path))
    ur = res["languages"]["ur"]
    assert ur["pairs_with_numbers"] == 2
    assert ur["flag_rate"]["ascii"] == 0.5 and ur["flag_rate"]["normalised"] == 0.0
    assert ur["corruption_recall"]["normalised"] == 1.0
    assert res["languages"]["fr"]["flag_rate"]["normalised"] == 0.5  # 3 pm -> 15 h is a real rewrite
    nc.figure(res, str(tmp_path / "f.png"))
