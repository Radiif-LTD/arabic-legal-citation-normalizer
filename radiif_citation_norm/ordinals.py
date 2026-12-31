"""Convert Arabic ordinal number words, as used in article citations, to integers.

Covers 1 to 999 in the forms lawyers write, for example:
"الثانية" (2), "السادسة عشرة" / "السادسة عشر" (16), "الخامسة والعشرون" (25),
"الخمسون بعد الخمسمائة" (550), "الثالثة عشرة بعد المائتين" (213), "المائتان" (200).
"""
import re

_UNITS = {
    "اول": 1, "اولي": 1, "حادي": 1, "حاديه": 1, "واحد": 1,
    "ثاني": 2, "ثانيه": 2,
    "ثالث": 3, "ثالثه": 3,
    "رابع": 4, "رابعه": 4,
    "خامس": 5, "خامسه": 5,
    "سادس": 6, "سادسه": 6,
    "سابع": 7, "سابعه": 7,
    "ثامن": 8, "ثامنه": 8,
    "تاسع": 9, "تاسعه": 9,
    "عاشر": 10, "عاشره": 10,
}
_TENS = {
    "عشرون": 20, "عشرين": 20,
    "ثلاثون": 30, "ثلاثين": 30,
    "اربعون": 40, "اربعين": 40,
    "خمسون": 50, "خمسين": 50,
    "ستون": 60, "ستين": 60,
    "سبعون": 70, "سبعين": 70,
    "ثمانون": 80, "ثمانين": 80,
    "تسعون": 90, "تسعين": 90,
}
_HUNDREDS = {
    "مائه": 100, "مئه": 100,
    "مائتان": 200, "مائتين": 200, "مئتان": 200, "مئتين": 200,
    "ثلاثمائه": 300, "ثلاثمئه": 300,
    "اربعمائه": 400, "اربعمئه": 400,
    "خمسمائه": 500, "خمسمئه": 500,
    "ستمائه": 600, "ستمئه": 600,
    "سبعمائه": 700, "سبعمئه": 700,
    "ثمانمائه": 800, "ثمانمئه": 800,
    "تسعمائه": 900, "تسعمئه": 900,
}
_TEEN = {"عشر", "عشره"}

ORDINAL_WORDS = set(_UNITS) | set(_TENS) | set(_HUNDREDS) | _TEEN | {"بعد"}


def fold(word: str) -> str:
    """Fold spelling variants: drop 'ال' and leading 'و', unify alef/ya/ta marbuta."""
    w = re.sub("[\u064B-\u0652\u0640]", "", word)
    w = re.sub("[أإآ]", "ا", w).replace("ى", "ي").replace("ة", "ه")
    if w.startswith("و") and len(w) > 3 and fold_core(w[1:]) in ORDINAL_WORDS:
        w = w[1:]
    return fold_core(w)


def fold_core(w: str) -> str:
    return w[2:] if w.startswith("ال") and len(w) > 3 else w


def ordinal_to_int(text: str):
    """Return the integer for an Arabic ordinal phrase, or None if it is not one."""
    words = [fold(w) for w in text.split()]
    if not words:
        return None
    total, part, seen = 0, 0, False
    for w in words:
        if w in _UNITS:
            part += _UNITS[w]
        elif w in _TEEN:
            part += 10
        elif w in _TENS:
            part += _TENS[w]
        elif w in _HUNDREDS:
            total += _HUNDREDS[w]
        elif w == "بعد":
            continue
        else:
            return None
        seen = True
    return (total + part) if seen else None


_FEM_UNITS = ["", "الأولى", "الثانية", "الثالثة", "الرابعة", "الخامسة", "السادسة", "السابعة", "الثامنة", "التاسعة"]
_FEM_TENS = ["", "العاشرة", "العشرون", "الثلاثون", "الأربعون", "الخمسون", "الستون", "السبعون", "الثمانون", "التسعون"]
_HUND_ALONE = ["", "المائة", "المائتان", "الثلاثمائة", "الأربعمائة", "الخمسمائة", "الستمائة", "السبعمائة", "الثمانمائة", "التسعمائة"]
_HUND_AFTER = ["", "المائة", "المائتين", "الثلاثمائة", "الأربعمائة", "الخمسمائة", "الستمائة", "السبعمائة", "الثمانمائة", "التسعمائة"]


def _below_100(n: int) -> str:
    u, t = n % 10, n // 10
    if n < 10:
        return _FEM_UNITS[n]
    if n == 10:
        return "العاشرة"
    if n < 20:
        return ("الحادية" if u == 1 else _FEM_UNITS[u]) + " عشرة"
    if u == 0:
        return _FEM_TENS[t]
    return ("الحادية" if u == 1 else _FEM_UNITS[u]) + " وال" + _FEM_TENS[t][2:]


def int_to_ordinal(n: int) -> str:
    """Feminine ordinal as used after 'المادة', for 1 to 999 (e.g. 213 -> 'الثالثة عشرة بعد المائتين')."""
    if not 1 <= n <= 999:
        raise ValueError("supported range is 1 to 999")
    h, rest = divmod(n, 100)
    if h == 0:
        return _below_100(rest)
    if rest == 0:
        return _HUND_ALONE[h]
    return _below_100(rest) + " بعد " + _HUND_AFTER[h]
