# Arabic Legal Citation Normalizer

A small, dependency-free Python tool that reads article citations in Arabic legal text and turns them into numbers you can compare, including the **written-out ordinal forms lawyers use**, such as `المادة الخمسون بعد الخمسمائة` (Article 550) or `م المادة الثالثة عشرة بعد المائتين` (Article 213). It also reads Egyptian-style citations (`القانون رقم 151 لسنة 2020`) and compares a model's cited article with the citations a lawyer wrote.

[العربية](README.ar.md)

> **About the test data:** `fixtures/lawyer_citations.jsonl` holds **22 citation strings written by lawyers** during Radiif's Saudi legal review work (December 2026), shown only as reviewers R1 to R3. They contain law names and article numbers only: no questions, answers or personal data. The expected values were checked by hand against each string. This tool reads the **format** of a citation; it does not check whether the article is the right one for a question, and nothing here is legal advice.

## Why

When you evaluate an Arabic legal AI model, you compare the article it cites with the article a lawyer says applies. Lawyers in Saudi Arabia often write the number in words, not digits. A digit-only extractor misses `المادة السادسة عشر` entirely, so the comparison silently drops the lawyer's reference. In Radiif's own review sample, 21 of the 22 citations that lawyers added wrote the article number in words.

## What's inside

| Path | What it is |
|---|---|
| `radiif_citation_norm/ordinals.py` | `ordinal_to_int` and `int_to_ordinal` for 1 to 999, with common spelling variants (عشر/عشرة, مائة/مئة, و-prefixed tens) |
| `radiif_citation_norm/parser.py` | `extract_citations`, `jurisdiction_hint` (SA for "نظام", EG for "القانون رقم .. لسنة .."), `compare` |
| `tools/citations.py` | Command line: `extract`, `ordinal`, `report` |
| `fixtures/lawyer_citations.jsonl` | 22 lawyer-written citations with expected law and article |
| `tests/` | Round trip for 1 to 999, all 22 lawyer citations, digits, sub-items, Arabic-Indic digits, Egyptian style |

## Example

```bash
python tools/citations.py extract "نظام الشركات: م المادة الثانية والخمسون بعد المائة"
# {"article": 152, "sub": null, "law": "نظام الشركات", "raw": "م المادة الثانية والخمسون بعد المائة", "jurisdiction_hint": "SA"}

python tools/citations.py extract "المادتان 178/2 و181 من نظام المرافعات الشرعية"
# two records: 178 (sub-item 2) and 181

python tools/citations.py ordinal 213
# الثالثة عشرة بعد المائتين

python tools/citations.py report reviews.jsonl
# counts of exact / same_law_other_article / other_law / unspecified / no_reference
```

`report` expects JSONL records with `model_cited_law`, `model_cited_article` and `expert_added_citations` (several citations separated by `|`), the format used in Radiif's review sample.

```bash
python -m unittest discover -s tests
```

## Works with

[saudi-legal-ai-eval](https://github.com/Radiif-LTD/saudi-legal-ai-eval) already extracts citations written with digits, such as `المادة (84) من نظام التحكيم`. This tool adds the written-out forms and the Egyptian style, so you can normalize lawyer references before scoring.

Read more on radiif.com:

- [How to test Arabic legal RAG retrieval: Recall@k, MRR and 7 checks](https://radiif.com/en/blog/test-arabic-legal-rag-retrieval)
- [How to test a Saudi legal AI model](https://radiif.com/en/blog/test-saudi-legal-ai-model)
- [Arabic LLM evaluation service](https://radiif.com/services/arabic-llm-evaluation?lang=en)
- [Arabic data review service](https://radiif.com/services/arabic-data-review?lang=en)
- [Radiif as a boutique Arabic data partner](https://radiif.com/arabic-data-partner?lang=en)

## More from Radiif

- Organization: [github.com/Radiif-LTD](https://github.com/Radiif-LTD)
- [arabic-legal-preference-kit](https://github.com/Radiif-LTD/arabic-legal-preference-kit): lawyer A/B rankings exported as DPO and SFT data
- [arabic-medical-ai-review-kit](https://github.com/Radiif-LTD/arabic-medical-ai-review-kit): review records and agreement for Arabic medical AI answers
- [saudi-legal-citation-trap](https://huggingface.co/datasets/RADIIF-LTD/saudi-legal-citation-trap) on Hugging Face
- Pilot requests: [radiif.com/contact](https://radiif.com/contact?lang=en)

Code: Apache 2.0.
