import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from radiif_citation_norm import compare, extract_citations, int_to_ordinal, jurisdiction_hint, ordinal_to_int  # noqa: E402


class OrdinalTests(unittest.TestCase):
    def test_round_trip_1_to_999(self):
        for n in range(1, 1000):
            self.assertEqual(ordinal_to_int(int_to_ordinal(n)), n, int_to_ordinal(n))

    def test_spelling_variants(self):
        self.assertEqual(ordinal_to_int("السادسة عشر"), 16)
        self.assertEqual(ordinal_to_int("السادسة عشرة"), 16)
        self.assertEqual(ordinal_to_int("الخمسون بعد الخمسمئة"), 550)
        self.assertEqual(ordinal_to_int("الحادي والعشرين"), 21)
        self.assertEqual(ordinal_to_int("الأولى"), 1)
        self.assertIsNone(ordinal_to_int("التجارية"))


class LawyerFixtureTests(unittest.TestCase):
    def test_all_lawyer_citations(self):
        for line in (ROOT / "fixtures" / "lawyer_citations.jsonl").read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            got = [{"law": c["law"], "article": c["article"]} for c in extract_citations(item["text"])]
            self.assertEqual(got, item["expected"], item["id"])


class ExtractTests(unittest.TestCase):
    def test_digits_parentheses_and_sub_items(self):
        cits = extract_citations("المادتان 178/2 و181 من نظام المرافعات الشرعية")
        self.assertEqual([(c["article"], c["sub"]) for c in cits], [(178, 2), (181, None)])
        self.assertEqual(cits[0]["law"], "نظام المرافعات الشرعية")

    def test_arabic_indic_digits(self):
        self.assertEqual(extract_citations("المادة (١٨٧) من نظام المرافعات الشرعية")[0]["article"], 187)

    def test_egyptian_style_and_hint(self):
        c = extract_citations("وفقا للمادة الخامسة من القانون رقم 151 لسنة 2020")[0]
        self.assertEqual((c["article"], c["law"]), (5, "القانون رقم 151 لسنة 2020"))
        self.assertEqual(jurisdiction_hint(c["law"]), "EG")
        self.assertEqual(jurisdiction_hint("نظام التحكيم"), "SA")

    def test_no_false_positive_on_plain_words(self):
        self.assertEqual(extract_citations("مادة خام تستخدم في الصناعة"), [])


class CompareTests(unittest.TestCase):
    refs = [{"law": "نظام الإثبات السعودي", "article": 14}]

    def test_outcomes(self):
        self.assertEqual(compare("نظام الإثبات", "14", self.refs), "exact")
        self.assertEqual(compare("نظام الإثبات", "16", self.refs), "same_law_other_article")
        self.assertEqual(compare("نظام المحاكم التجارية", "14", self.refs), "other_law")
        self.assertEqual(compare("الأنظمة السعودية", "غير محدد", self.refs), "unspecified")
        self.assertEqual(compare("نظام الإثبات", "14", []), "no_reference")


if __name__ == "__main__":
    unittest.main()
