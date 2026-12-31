"""Find article citations in Arabic legal text and turn them into structured records."""
import re

from .ordinals import ORDINAL_WORDS, fold, ordinal_to_int

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_MARKER = re.compile(r"(?:(?<=\s)|^)(?:م\.?\s+)?(?:لل|ال|بال)?(?:مادت(?:ان|ين)|ماد(?:ة|ه))(?=[\s(]|$)|(?:(?<=\s)|^)م\.?(?=\s*\(?\d)")
_NUM = re.compile(r"\s*\(?\s*(\d{1,4})\s*\)?(?:\s*/\s*(\d{1,3}))?")
_AND_NUM = re.compile(r"\s*و\s*\(?\s*(\d{1,4})\s*\)?")
_LAW_AFTER = re.compile(
    r"^\s*(?:من|في)\s+((?:ال)?(?:لائحة التنفيذية ل|أدلة الإجرائية ل)?(?:نظام|قانون|القانون)"
    r"(?:\s+رقم\s+\d+\s+لسنة\s+\d{4})?(?:\s+(?!و?(?:المادة|من|في|على|الذي|التي)\b)[^\s،,.:;()]+){0,4})"
)
_LAW_BEFORE = re.compile(r"((?:ال)?(?:لائحة التنفيذية ل|أدلة الإجرائية ل)?(?:نظام|قانون)[^:\n]{0,60}?)\s*:\s*$")


def normalize(text: str) -> str:
    """Western digits, no tatweel or diacritics, single spaces."""
    text = text.translate(_DIGITS)
    text = re.sub("[\u064B-\u0652\u0640]", "", text)
    return re.sub(r"[ \t]+", " ", text)


def _ordinal_after(s: str):
    words, out = s.split(), []
    for w in words[:8]:
        clean = w.strip("،,.:;()")
        if fold(clean) in ORDINAL_WORDS:
            out.append(clean)
            if clean != w:
                break
        else:
            break
    if not out:
        return None, 0
    value = ordinal_to_int(" ".join(out))
    if value is None:
        return None, 0
    end = 0
    for w in out:
        end = s.index(w, end) + len(w)
    return value, end


def extract_citations(text: str):
    """Return a list of {article, sub, law, raw} found in the text."""
    t = normalize(text)
    found = []
    for m in _MARKER.finditer(t):
        rest = t[m.end():]
        articles, consumed, sub = [], 0, None
        n = _NUM.match(rest)
        if n:
            articles.append(int(n.group(1)))
            sub = int(n.group(2)) if n.group(2) else None
            consumed = n.end()
            while True:
                more = _AND_NUM.match(rest[consumed:])
                if not more:
                    break
                articles.append(int(more.group(1)))
                consumed += more.end()
        else:
            value, consumed = _ordinal_after(rest)
            if value is None:
                continue
            articles.append(value)
        law = None
        after = _LAW_AFTER.match(rest[consumed:])
        if after:
            law = after.group(1).strip()
        else:
            before = _LAW_BEFORE.search(t[max(0, m.start() - 80):m.start()])
            if before:
                law = before.group(1).strip()
        raw = t[m.start():m.end() + consumed].strip()
        for i, a in enumerate(articles):
            found.append({"article": a, "sub": sub if i == 0 else None, "law": law, "raw": raw})
    return found


def jurisdiction_hint(law_name):
    """A hint, not a ruling: 'SA' for Saudi-style 'نظام', 'EG' for 'القانون رقم .. لسنة ..'."""
    if not law_name:
        return None
    if re.search(r"(?:ال)?قانون\s+رقم\s+\d+\s+لسنة\s+\d{4}", law_name):
        return "EG"
    if re.search(r"(?:^|\s|ل)نظام", law_name):
        return "SA"
    return None


def _law_key(name):
    if not name:
        return ""
    k = normalize(name)
    k = re.sub(r"\s+السعودي$", "", k.strip())
    return fold(k.replace(" ", "_"))


def compare(cited_law, cited_article, reference_citations):
    """Compare a model's cited (law, article) with reference citations.

    Returns 'unspecified', 'exact', 'same_law_other_article', 'other_law' or 'no_reference'.
    """
    if not reference_citations:
        return "no_reference"
    try:
        art = int(str(cited_article).translate(_DIGITS))
    except (TypeError, ValueError):
        return "unspecified"
    key = _law_key(cited_law)
    same_law = [c for c in reference_citations if c.get("law") and _law_key(c["law"]) == key]
    if any(c["article"] == art for c in same_law):
        return "exact"
    return "same_law_other_article" if same_law else "other_law"
