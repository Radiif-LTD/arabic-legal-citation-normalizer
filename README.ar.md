<div dir="rtl" align="right">

# أداة توحيد الإحالات القانونية العربية

أداة صغيرة بلغة بايثون، بلا أي مكتبات إضافية، تقرأ الإحالات إلى المواد في النصوص القانونية العربية وتحوّلها إلى أرقام يمكن مقارنتها، بما فيها **الأرقام المكتوبة بالحروف كما يكتبها المحامون**، مثل `المادة الخمسون بعد الخمسمائة` (المادة 550) أو `م المادة الثالثة عشرة بعد المائتين` (المادة 213). وتقرأ أيضاً الإحالات بالأسلوب المصري (`القانون رقم 151 لسنة 2020`)، وتقارن المادة التي استشهد بها النموذج بالإحالات التي كتبها المحامي.

[English](README.md)

> **عن بيانات الاختبار:** يحتوي الملف `fixtures/lawyer_citations.jsonl` على **22 إحالة كتبها محامون** أثناء أعمال المراجعة القانونية السعودية في رديف (ديسمبر 2026)، ويظهر المراجعون فيها بالرموز R1 إلى R3 فقط. وهي أسماء أنظمة وأرقام مواد فقط، بلا أسئلة أو إجابات أو بيانات شخصية. وراجعنا القيم المتوقعة يدوياً مقابل كل إحالة. الأداة تقرأ **شكل** الإحالة فقط، ولا تتحقق من أن المادة هي الصحيحة للسؤال، ولا شيء هنا استشارة قانونية.

## لماذا هذه الأداة؟

عند تقييم نموذج ذكاء اصطناعي قانوني عربي، تقارن المادة التي يستشهد بها النموذج بالمادة التي يقول المحامي إنها تنطبق. والمحامون في السعودية يكتبون رقم المادة كثيراً بالحروف لا بالأرقام. فالأداة التي تقرأ الأرقام فقط تُسقط `المادة السادسة عشر` كلياً، وتضيع إحالة المحامي من المقارنة دون أن تلاحظ. وفي عينة المراجعة الخاصة برديف، كتب المحامون رقم المادة بالحروف في 21 من الإحالات الـ22 التي أضافوها.

## المحتويات

| المسار | الوصف |
|---|---|
| `radiif_citation_norm/ordinals.py` | `ordinal_to_int` و`int_to_ordinal` من 1 إلى 999، مع أشهر الفروق في الكتابة (عشر/عشرة، مائة/مئة، العشرات المسبوقة بالواو) |
| `radiif_citation_norm/parser.py` | `extract_citations` و`jurisdiction_hint` (السعودية عند "نظام"، ومصر عند "القانون رقم .. لسنة ..") و`compare` |
| `tools/citations.py` | سطر الأوامر: `extract` و`ordinal` و`report` |
| `fixtures/lawyer_citations.jsonl` | 22 إحالة كتبها محامون مع النظام والمادة المتوقعين |
| `tests/` | اختبار التحويل ذهاباً وإياباً من 1 إلى 999، والإحالات الـ22، والأرقام، والبنود الفرعية، والأرقام العربية الهندية، والأسلوب المصري |

## مثال

```bash
python tools/citations.py extract "نظام الشركات: م المادة الثانية والخمسون بعد المائة"
# {"article": 152, "law": "نظام الشركات", "jurisdiction_hint": "SA", ...}

python tools/citations.py ordinal 213
# الثالثة عشرة بعد المائتين

python tools/citations.py report reviews.jsonl
```

يتوقع أمر `report` ملف JSONL فيه الحقول `model_cited_law` و`model_cited_article` و`expert_added_citations` (وتُفصل الإحالات المتعددة بعلامة `|`)، وهو الشكل المستخدم في عينة المراجعة الخاصة برديف.

## تعمل مع

مستودع [saudi-legal-ai-eval](https://github.com/Radiif-LTD/saudi-legal-ai-eval) يستخرج الإحالات المكتوبة بالأرقام مثل `المادة (84) من نظام التحكيم`. وهذه الأداة تضيف الأشكال المكتوبة بالحروف والأسلوب المصري، لتوحيد إحالات المحامين قبل احتساب النتائج.

اقرأ المزيد على موقع رديف:

- [كيف تختبر الاسترجاع في أنظمة RAG القانونية العربية](https://radiif.com/blog/test-arabic-legal-rag-retrieval)
- [كيف تختبر نموذج ذكاء اصطناعي قانوني سعودي](https://radiif.com/blog/test-saudi-legal-ai-model)
- [خدمة تقييم النماذج اللغوية العربية](https://radiif.com/services/arabic-llm-evaluation)
- [خدمة تدقيق البيانات العربية](https://radiif.com/services/arabic-data-review)
- [رديف شريك بيانات عربية متخصص](https://radiif.com/arabic-data-partner)

## المزيد من رديف

- حساب المنظمة: [github.com/Radiif-LTD](https://github.com/Radiif-LTD)
- [arabic-legal-preference-kit](https://github.com/Radiif-LTD/arabic-legal-preference-kit): مقارنات المحامين بين إجابتين وتصديرها كبيانات DPO وSFT
- [arabic-medical-ai-review-kit](https://github.com/Radiif-LTD/arabic-medical-ai-review-kit): سجلات مراجعة إجابات الذكاء الاصطناعي الطبي العربي
- [saudi-legal-citation-trap](https://huggingface.co/datasets/RADIIF-LTD/saudi-legal-citation-trap) على Hugging Face
- لطلب تجربة: [radiif.com/contact](https://radiif.com/contact)

الترخيص: Apache 2.0.

</div>
