#!/usr/bin/env python3
"""Command line for radiif_citation_norm (standard library only).

  python tools/citations.py extract "نظام الإثبات: م المادة التاسعة والعشرون"
  python tools/citations.py ordinal 213
  python tools/citations.py report reviews.jsonl
"""
import json
import pathlib
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from radiif_citation_norm import compare, extract_citations, int_to_ordinal, jurisdiction_hint  # noqa: E402


def cmd_extract(text):
    for c in extract_citations(text):
        c["jurisdiction_hint"] = jurisdiction_hint(c["law"])
        print(json.dumps(c, ensure_ascii=False))


def cmd_report(path):
    """Compare model_cited_law/model_cited_article with expert_added_citations in a JSONL file."""
    counts = Counter()
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        refs = []
        for part in (r.get("expert_added_citations") or "").split("|"):
            refs.extend(extract_citations(part))
        counts[compare(r.get("model_cited_law"), r.get("model_cited_article"), refs)] += 1
    print(json.dumps(dict(counts), ensure_ascii=False, indent=1))


def main(argv):
    if len(argv) < 3 or argv[1] not in {"extract", "ordinal", "report"}:
        print(__doc__)
        return 2
    if argv[1] == "extract":
        cmd_extract(" ".join(argv[2:]))
    elif argv[1] == "ordinal":
        print(int_to_ordinal(int(argv[2])))
    else:
        cmd_report(argv[2])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
