# Math Teacher Toolkit — مذكرة المعلم للرياضيات (الصفوف 1–4)

مذكرة تحضير المعلم الشاملة لمنهج الرياضيات من الصف الأول إلى الصف الرابع الابتدائي (Term 1) — إعداد **Mr. Ali Ashraf**.

## الهدف المطلوب

1. إضافة **رسومات توضيحية** لأي مسألة أو مثال محتاج رسمة (مسائل كلامية، خط الأعداد، الساعة، المساحة والمحيط، القسمة، الرسوم البيانية… إلخ).
2. إضافة **حاجة مفيدة لشرح كل درس** (بطاقة سبورة / سؤال تحقق سريع / ملاحظة تدريس).
3. توثيق كل اللي اتعمل واللي لسه ناقص في الملف ده، ورفع كل البيانات على GitHub.

---

## ✅ اللي اتنفذ

### 1) شغل سابق (قبل الريبو ده)
- اتعملت نسخة اسمها `Grades 1-4 Math Teacher Master Prep Illustrated Expanded` (314 صفحة):
  - الصفحات الأصلية 1–250 زي ما هي.
  - ملحق بصري في الآخر (صفحات 251–314): غلاف + فهرس + بطاقات رسومات للسبورة من 001 لـ 123 (رسمة + مثال محلول + سؤال تحقق + ملاحظة تدريس عربي/إنجليزي).
- ⚠️ **الملف ده مش موجود في الريبو** — لو عايز نحتفظ بيه، ارفعه في `output/legacy/`.

### 2) في الريبو ده (26 ديسمبر 2026)
- [x] رفع الملف الأصلي: `source/Grades_1_to_4_Math_Teacher_Master_Prep_ALL_compressed.pdf` (499 صفحة A4، 19 ميجا).
- [x] تحليل هيكل الملف كامل: الصف 1: صفحات 1–115 · الصف 2: 116–225 · الصف 3: 226–343 · الصف 4: 344–499. **123 درس / مجموعة دروس** وحوالي **765 مثال (Ex)**. الملف الأصلي مفيهوش أي صور.
- [x] فهرس الدروس: [`data/LESSON_INDEX.md`](data/LESSON_INDEX.md) + `data/lessons.json` + `data/pages.json`.
- [x] نص كل درس مستخرج: `data/lesson_text/NNN.txt`.
- [x] **تخطيط الرسومات بالذكاء الاصطناعي** (`scripts/03_generate_specs.py` + `scripts/card_prompt.txt`): لكل درس اتحددت 3–4 أمثلة من الدرس نفسه محتاجة رسمة، ونوع الرسمة وأرقامها، والإجابة، وشرح بالعامي، وسؤال تحقق سريع، ونصيحة سبورة، وغلطة شائعة وعلاجها → `data/specs/NNN.json`.
  - **اتعمل لـ 59 درس من 123** (الدروس 001–058 + 100) = الصف الأول كله + الصف الثاني كله + أول درس في الصف الثالث + درس واحد من الصف الرابع.
- [x] **مولّد البطاقات** `scripts/render_card.py`: بيرسم صفحة A4 «بطاقة السبورة المصوّرة» بنفس ألوان المذكرة. أنواع الرسومات: ساعات، خط أعداد بقفزات، Ten frames، Bar model، مكعبات العشرات والمئات، جدول القيمة المكانية، جمع/طرح رأسي بالحمل والاستلاف، مصفوفات، رسوم بيانية أعمدة، مقارنة أطوال، مسطرة، مكاييل، ترتيب (أول/ثاني…)، عدّ وشطب، خطوات حل.
  - عربي بالاتجاه الصحيح (RTL) بخطوط Noto (`fonts/`، رخصة OFL).
  - فحص آلي لأي نص عربي مقطوع/مزنوق أو رسمة فشلت → `data/render_warnings.json` (**0 تحذيرات**).
- [x] **بناء الملف النهائي** `scripts/04_build_pdf.py`: كل بطاقة اتحطت **بعد آخر صفحة في درسها على طول**، مع Bookmarks (الصف ← الدرس ← البطاقة).
  - الناتج: [`output/Grades_1_to_4_Math_Teacher_Master_Prep_ILLUSTRATED.pdf`](output/Grades_1_to_4_Math_Teacher_Master_Prep_ILLUSTRATED.pdf) — **558 صفحة** (499 أصلية + 59 بطاقة)، 23 ميجا.
- [x] مراجعة بصرية للـ 59 بطاقة كلها (Contact sheets): الرسومات والنصوص سليمة ومفيش تداخل.

---

## ⏳ اللي لسه ناقص (To-Do)

| # | المهمة | الحالة |
|---|---|---|
| 1 | تخطيط ورسم بطاقات **64 درس الباقيين** (الصف 3 تقريبًا كله + الصف 4 كله) | ⏳ وقف لما رصيد الذكاء الاصطناعي في مساحة العمل خلص (HTTP 402) |
| 2 | رسومات مخصوصة للصف 3 و4 لسه محتاجة تتجرب على بيانات حقيقية: مجموعات القسمة، شبكة المساحة، المحيط، الكسور | ⏳ المولّد فيه أنواع عامة، هتتراجع مع البطاقات الجديدة |
| 3 | مراجعة يدوية للدروس اللي مفيهاش `Ex n`: الصف 2 الوحدة 1 درس 3، الصف 3 الوحدة 6 دروس 2 و3، الصف 4 الوحدة 1 دروس 3 و4 | ⏳ |
| 4 | مراجعة المعلم لصحة الأرقام في البطاقات (اتولدت بالذكاء الاصطناعي من نص الدرس) | ⏳ مستحسن قبل الطباعة |
| 5 | نسخة الـ 314 صفحة القديمة مش موجودة | ⏳ ارفعها في `output/legacy/` لو محتاجها |

### إزاي تكمّل الباقي
```bash
pip install pymupdf matplotlib
export LOVABLE_API_KEY=...            # مفتاح AI gateway
python scripts/03_generate_specs.py   # بيكمّل الدروس اللي ملهاش data/specs/NNN.json بس
python scripts/04_build_pdf.py        # بيرسم البطاقات الناقصة ويبني الـ PDF من جديد
```

### الدروس اللي لسه ملهاش بطاقة (64)
| # | الصف | الوحدة | العنوان | الدرس | صفحات المذكرة |
|---|---|---|---|---|---|
| 059 | 3 | 1 | Rules Of Multiplication | Lesson 2 | 234–237 |
| 060 | 3 | 1 | Rules Of Multiplication | Lessons 3 & 4 | 238–240 |
| 061 | 3 | 1 | Rules Of Multiplication | Lesson 5 | 241–244 |
| 062 | 3 | 2 | Time And Duration | Lesson 1 | 245–248 |
| 063 | 3 | 2 | Time And Duration | Lesson 2 | 249–252 |
| 064 | 3 | 2 | Time And Duration | Lesson 3 | 253–256 |
| 065 | 3 | 3 | Division | Lesson 1 | 257–260 |
| 066 | 3 | 3 | Division | Lessons 2 & 3 | 261–263 |
| 067 | 3 | 3 | Division | Lesson 4 | 264–267 |
| 068 | 3 | 4 | Addition And Subtraction | Lesson 1 | 268–271 |
| 069 | 3 | 4 | Addition And Subtraction | Lessons 2 & 3 | 272–274 |
| 070 | 3 | 4 | Addition And Subtraction | Lesson 4 | 275–278 |
| 071 | 3 | 5 | Length | Lesson 1 | 279–282 |
| 072 | 3 | 5 | Length | Lesson 2 | 283–286 |
| 073 | 3 | 6 | Organizing Data | Lesson 1 | 287–290 |
| 074 | 3 | 6 | Organizing Data | Lessons 2 & 3 | 291–294 |
| 075 | 3 | 6 | Organizing Data | Lesson 4 | 295–298 |
| 076 | 3 | 7 | Mental Math | Lesson 1 | 299–302 |
| 077 | 3 | 7 | Mental Math | Lesson 2 | 303–307 |
| 078 | 3 | 8 | Division With Remainders | Lessons 1 & 2 | 308–311 |
| 079 | 3 | 8 | Division With Remainders | Lessons 3 & 4 | 312–315 |
| 080 | 3 | 9 | Numbers Bigger Than 10,000 | Lesson 1 | 316–319 |
| 081 | 3 | 9 | Numbers Bigger Than 10,000 | Lesson 2 | 320–323 |
| 082 | 3 | 9 | Numbers Bigger Than 10,000 | Lesson 3 | 324–327 |
| 083 | 3 | 9 | Numbers Bigger Than 10,000 | Lesson 4 | 328–331 |
| 084 | 3 | 10 | Vertical Multiplication (Part 1) | Lesson 1 | 332–335 |
| 085 | 3 | 10 | Vertical Multiplication (Part 1) | Lessons 2 & 3 | 336–339 |
| 086 | 3 | 10 | Vertical Multiplication (Part 1) | Lessons 4 & 5 | 340–344 |
| 087 | 4 | 1 | Place Value | Lessons 1 & 2 | 345–348 |
| 088 | 4 | 1 | Place Value | Lessons 3 & 4 | 349–352 |
| 089 | 4 | 1 | Place Value | Lessons 5 & 6 | 353–356 |
| 090 | 4 | 1 | Place Value | Lesson 7 | 357–360 |
| 091 | 4 | 1 | Place Value | Lesson 8 | 361–365 |
| 092 | 4 | 2 | Addition & Subtraction Strategies | Lesson 1 | 366–369 |
| 093 | 4 | 2 | Addition & Subtraction Strategies | Lesson 2 | 370–373 |
| 094 | 4 | 2 | Addition & Subtraction Strategies | Lesson 3 | 374–377 |
| 095 | 4 | 2 | Addition & Subtraction Strategies | Lesson 4 | 378–381 |
| 096 | 4 | 2 | Addition & Subtraction Strategies | Lesson 5 | 382–386 |
| 097 | 4 | 3 | Concepts Of Measurement | Lesson 1 | 387–391 |
| 098 | 4 | 3 | Concepts Of Measurement | Lesson 2 | 392–395 |
| 099 | 4 | 3 | Concepts Of Measurement | Lesson 3 | 396–399 |
| 101 | 4 | 3 | Concepts Of Measurement | Lesson 6 | 405–409 |
| 102 | 4 | 3 | Concepts Of Measurement | Lesson 7 | 410–413 |
| 103 | 4 | 4 | Area And Perimeter | Lesson 1 | 414–417 |
| 104 | 4 | 4 | Area And Perimeter | Lesson 2 | 418–421 |
| 105 | 4 | 4 | Area And Perimeter | Lesson 3 | 422–425 |
| 106 | 4 | 4 | Area And Perimeter | Lesson 4 | 426–429 |
| 107 | 4 | 5 | Multiplication As A Relationship | Lesson 1 | 430–433 |
| 108 | 4 | 5 | Multiplication As A Relationship | Lessons 2 & 3 | 434–437 |
| 109 | 4 | 5 | Multiplication As A Relationship | Lessons 4 & 5 | 438–441 |
| 110 | 4 | 5 | Multiplication As A Relationship | Lessons 6 & 7 | 442–445 |
| 111 | 4 | 6 | Factors And Multiples | Lessons 1 & 2 | 446–449 |
| 112 | 4 | 6 | Factors And Multiples | Lesson 3 | 450–453 |
| 113 | 4 | 6 | Factors And Multiples | Lessons 4 & 5 | 454–458 |
| 114 | 4 | 6 | Factors And Multiples | Lesson 6 | 459–462 |
| 115 | 4 | 7 | Multiplication & Division | Lessons 1 & 2 | 463–466 |
| 116 | 4 | 7 | Multiplication & Division | Lessons 3 & 4 | 467–470 |
| 117 | 4 | 7 | Multiplication & Division | Lesson 5 | 471–474 |
| 118 | 4 | 7 | Multiplication & Division | Lesson 6 | 475–478 |
| 119 | 4 | 7 | Multiplication & Division | Lesson 7 | 479–482 |
| 120 | 4 | 7 | Multiplication & Division | Lesson 8 | 483–486 |
| 121 | 4 | 7 | Multiplication & Division | Lessons 9 & 10 | 487–491 |
| 122 | 4 | 7 | Multiplication & Division | Lesson 11 | 492–495 |
| 123 | 4 | 8 | Order Of Operations | Lessons 1 & 2 | 496–499 |

### ملاحظات اتلاحظت في التحليل
- ترقيم الفوتر بيبدأ من جديد مع كل صف، فالفهرس بيستخدم رقم صفحة الـ PDF الفعلي.
- النص العربي في الـ PDF الأصلي متخزّن بترتيب بصري، فالشرح العربي في البطاقات اتكتب من جديد.
- آخر درس في كل صف كان بيتحسب لحد صفحات غلاف الصف اللي بعده؛ اتصلّح في البناء عشان البطاقة تيجي قبل الغلاف.

---

## هيكل الريبو

```
source/   الملف الأصلي
data/     فهرس الدروس وبيانات التحليل
scripts/  سكريبتات التحليل والتوليد
output/   الملف النهائي المصوّر
fonts/    خطوط Noto المستخدمة في البطاقات
```

> الريبو مربوط بـ Lovable — أي تعديل هنا بيتزامن مع المشروع.
