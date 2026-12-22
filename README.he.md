<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/banner-he-dark.svg">
  <img alt="noisy-tv-measurement-channel: דגימה חוזרת בלבד משנה את ציון האחזור של מודל ההטמעה מבוסס גיבוב (d=32) פי ‎2.211 מדעיכת העדכניות של יום אחד." src="assets/brand/banner-he-light.svg" width="100%">
</picture>

**רעש מכשירי שאינו מתוקצב במכשור המוטיבציה הפנימית של סוכני LLM: בעיית ה-noisy TV, צעד אחד לפני התגמול.**

[English](README.md) · [Português (Brasil)](README.pt-BR.md) · [Español](README.es.md) · [Italiano](README.it.md) · **עברית**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22112679.svg)](https://doi.org/10.5281/zenodo.22112679)
[![License: Apache-2.0](https://img.shields.io/badge/code-Apache--2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](requirements.txt)
[![Tests](https://img.shields.io/badge/tests-37_passing-brightgreen.svg)](tests/)
[![Reproducible](https://img.shields.io/badge/provenance-SHA--256%20chain-success.svg)](REPRODUCIBILITY.md)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18556/badge)](https://www.bestpractices.dev/projects/18556)

</div>

> [!IMPORTANT]
> **ממצא.** מודל הטמעה (embedder), מדד תזוזה וטמפרטורת דגימה יוצרים *מכשיר*, ולמכשיר הזה יש רצפת רעש. תחת גירוי זהה, מודל
> ההטמעה מבוסס גיבוב המאפיינים עם *d* = 32 (התצורה של סוכן בייצור) משנה את איבר הציון של האחזור ב-**‎0.2507 RMS**: פי
> **‎2.211** מדעיכת העדכניות של יום אחד ופי **‎2.507** מנקודת חשיבות אחת. סף חידוש פשוט, השווה מספרית לנקודת חשיבות
> אחת (θ = ‎0.10), מופעל מדגימה חוזרת בלבד ב-**‎15.3% וב-‎8.1%** מהזוגות של שתי חלוקות ללא חפיפה (זוגיות *p* =
> ‎0.028), ואפילו מקודד סמנטי בעל מספר ממדים מתאים מבזבז **‎0.576** מיום דעיכה על דגימה חוזרת בלבד. במדגם נוחות של
> 8 בסיסי קוד ציבוריים של זיכרון לסוכנים, אף אחד אינו מבטא את הסף שלו ביחידות של רצפת המכשיר שלו עצמו
> ("אף אחד" התחום בחיפוש של ארבעה מונחים).

> [!WARNING]
> **היקף.** אוסף אחד של 60 פתקים, גירוי אחד, מכונה אחת. המדד נקבע בתיקון מאוחר לנתונים ומתוארך, ולכן המספרים האלה
> חקרניים ולא נרשמו מראש.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/cards-he-dark.svg">
  <img alt="‎2.211× יום אחד של דעיכת עדכניות: רצפת הדגימה החוזרת של ביטוי הציון במודל ההטמעה מבוסס גיבוב (d=32); ‎15.3% / ‎8.1% מהזוגות מפעילים סף של 0.10 רק מדגימה חוזרת, בשתי החלוקות ללא חפיפה (23/150, 12/149); ‎0.576 מיום דעיכת עדכניות נצרך בדגימה חוזרת בלבד על ידי מקודד סמנטי בעל מספר ממדים מתאים (ONNX, d=384); 0/8 מערכות זיכרון לסוכנים שנבדקו מביעות את הסף ביחידות של רצפת הכלי שלהן" src="assets/brand/cards-he-light.svg" width="100%">
</picture>

<div dir="rtl">

חבילת שחזור למאמר *The Noisy TV in the Measurement Channel: Unbudgeted Instrument Noise in the Intrinsic-Motivation
Instrumentation of LLM Agents* (Codex Hash Research Laboratory). המאמר קיים באנגלית בלבד ומצורף כאן כ-[PDF](docs/paper/paper-final-en.pdf)
וכ-[DOCX](docs/paper/paper-final-en.docx); אין מהדורה בעברית.

## מה התרומה

1. **מסגור, שם ופרוטוקול שאומץ מתחומים אחרים.** לכידת רעש בערוץ ה*מדידה*, עוד לפני שקיים תגמול כלשהו: סוכן LLM מחשב חידוש באמצעות מודל
   הטמעה של משפטים על טקסט שנדגם בטמפרטורה, והמכשיר הזה יכול להפעיל את הטריגר בעצמו. הפרוטוקול הוא מודל האפס של דגימה חוזרת (מקבעים את
   הגירוי, מניחים רק למכשיר להשתנות, מפרסמים את הרצפה ומבטאים כל סף ביחידות שלה), והוא מאומץ מהמטרולוגיה, מגבולות הגילוי
   בכימיה אנליטית ומאינדקס השינוי המהימן; שום דבר מזה לא הומצא כאן.
2. **הדגמה חתומה בסביבה נקייה וביקורת.** הקורפוס, הקוד, הרישום המוקדם, הציונים והאיורים משורשרים בגיבוב בסדר קבוע, עם תיקון
   מאוחר לנתונים שהוצהר ותוארך במקום להיבלע. שמונה מערכות זיכרון ציבוריות לסוכנים נקראו בקומיטים מקובעים בנוגע לשער השולט במה שנכתב, מה שנשלף ועל מה שהסוכן מבצע רפלקציה (שש עם קבוע קשיח בקוד; שתיים, Letta ו-Voyager, ללא סף דמיון כלל); הקישורים הקבועים נמצאים ב-[`docs/audit-receipts.md`](docs/audit-receipts.md).
3. **כלי כיול.** [`code/calibrate.py`](code/calibrate.py) מקבל מודל הטמעה, אוסף וקורפוס של יצירות חוזרות של גירוי אחד, ומוציא את הרצפה ואת הרצפה ביחידות אות; עם `--trigger-threshold` הוא מוציא גם את הסף ביחידות רצפה. הוא יצא חתום, כשחמשת הפגמים הידועים שלו פורסמו כתור תיקונים ותוקנו בחתימה החדשה המתוארכת
   ל-2026-08-13.

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/chart-he-dark.svg">
  <img alt="רצפת ביטוי הציון באחזור בדגימה חוזרת בלבד, בימי דעיכת עדכניות: יום אחד של דעיכת עדכניות (ייחוס) ‎1.000; מודל הטמעה מבוסס גיבוב, d = 32 (בייצור) ‎2.211; מודל הטמעה מבוסס גיבוב, d = 384 (ביקורת) ‎0.638; מקודד סמנטי (ONNX), d = 384 ‎0.576" src="assets/brand/chart-he-light.svg" width="100%">
</picture>

<div dir="rtl">

## רואים את זה עובד

</div>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo/verify-dark.gif">
  <img alt="הקלטת מסוף: python3 scripts/verify_chain.py מדפיס CHAIN INTACT; אחר כך python3 run_all.py מריץ את הבדיקות, מצייר מחדש את האיורים ומאמת את השרשרת שוב" src="assets/demo/verify-light.gif" width="760">
</picture>
</p>

<div dir="rtl">

## במבט אחד

| | |
|---|---|
| גירוי | הנחיה קבועה אחת, 300 יצירות, טמפרטורה ‎0.8, מנוע `deepseek/deepseek-v4-flash-0731` עם הספק מקובע; נוצר פעם אחת ואז הוקפא |
| אוסף | 60 פתקים; 299 זוגות רצופים, או 150 ו-149 בשתי החלוקות ללא חפיפה |
| מכשירים | גיבוב מאפיינים עם *d* = 32 (התצורה בייצור), גיבוב מאפיינים עם *d* = 384 (ביקורת ממדית), מקודד המשפטים ONNX בשם `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` עם *d* = 384 |
| אותות | יום אחד של דעיכת עדכניות = ‎0.1133; נקודת חשיבות אחת = ‎0.100; סף θ = ‎0.10 |
| חותם | ריצה `20260825T042253Z`, 68 קבצים ב-10 שלבים |
| בדיקות | 37 (pytest); `run_all.py` מריץ 19 מהן |
| תלויות | מסלול 1: ספרייה סטנדרטית ו-matplotlib; מסלול 2: numpy, onnxruntime, tokenizers והורדה של מודל בגודל ‎470 MB |

## התחלה מהירה

</div>

```bash
git clone https://github.com/ulissesflores/noisy-tv-measurement-channel.git
cd noisy-tv-measurement-channel
python3 -m pip install -r requirements.txt   # מסלול 1: matplotlib בלבד
set -o pipefail
python3 run_all.py 2>&1 | grep -E 'INTACT|passed|written'
```

<div dir="rtl">

הפלט הצפוי:

</div>

```text
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
14 harness tests passed
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
5 reproducibility-guard tests passed
[figures] 3 written to output/figures-replicated/
[PASS] CHAIN INTACT — chain_head 5c84bcfebad69c49b1eda88068e453c9ac52f90b112d38f008a262c59b12ef6f (20260825T042253Z)
All replication steps passed (chain verified before AND after).
```

<div dir="rtl">

`run_all.py` כותב רק ליעדים שהבדיקות החתומות מצהירות עליהם ומאשרות שהם זרים לכל תבנית חתומה (`output/figures-replicated/`
במסלול 1; המסלול הכבד וסקריפטי הניתוח מוסיפים את `output/rederived/`, `models/` ו-`analysis/replicated/`), ולכן שחזור
לא יכול להיחשב בטעות כשינוי בלתי מורשה. הוא מריץ 19 מתוך 37 הבדיקות; להרצת
כולן: `python3 -m pip install pytest && python3 -m pytest tests`. המסלול הכבד (`python3 run_all.py --with-rederive`) מתואר
ב-[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## תוצאות

| מכשיר | רצפת איבר הציון (RMS) | בימי דעיכה | בנקודות חשיבות | שיעור ההפעלה של θ = ‎0.10 במודל האפס של דגימה חוזרת |
|---|---:|---:|---:|---|
| גיבוב מאפיינים, *d* = 32 (התצורה בייצור) | ‎0.2507 | ‎2.211 | ‎2.507 | **‎15.3% ו-‎8.1%**: שתי החלוקות ללא חפיפה (23/150 ו-12/149), ההצגה העיקרית משום שמבחן הזוגיות דוחה חילופיות (*p* = ‎0.028); מצטבר ‎11.7% מתוך זוגות רצופים (35/299) |
| מקודד משפטים סמנטי ONNX, *d* = 384 | ‎0.0653 | ‎0.576 | ‎0.653 | **‎5.7%** (17/299; זוגיות *p* = ‎0.889, ולכן הבדיקה אינה מוצאת הבדל בין שתי החלוקות) |
| גיבוב מאפיינים, *d* = 384 (ביקורת ממדית) | ‎0.0723 | ‎0.638 | ‎0.723 | **0%** (0/299) |

כל נתון בטבלה הזו, באיורים ובממצא נקרא מ-[`output/calibration.json`](output/calibration.json) ומ-[`analysis/v3_disjoint_ci.json`](analysis/v3_disjoint_ci.json)
בידי [`assets/brand/make_brand.py`](assets/brand/make_brand.py) ונעול בידי [`tests_readme/test_brand_numbers.py`](tests_readme/test_brand_numbers.py).
שני ערכי ה-*p* של הזוגיות הם היוצא מן הכלל: אין סקריפט במאגר הזה שמחשב אותם; המאמר החתום מדפיס אותם (סעיף 7.1), והבדיקה קוראת
אותם מקובץ ה-DOCX. מפת הטענות-לקבצים של הניתוח המאוחר לנתונים היא [`analysis/README.md`](analysis/README.md). הסף θ = ‎0.10 ומסקנת הביקורת 0/8 של הביקורת הם קבועים מוצהרים ולא מחושבים.

שתי המדידות שונות: עמודות הרצפה הן השינוי RMS של קוסינוס אחד בין שאילתה לפתק; עמודת ההפעלה היא השיעור שבו השינוי ב*כיסוי top-4* (ממוצע ארבעת ערכי הדמיון הגבוהים ביותר, חסום ל-⁦[0, 1]⁩) מגיע ל-θ. בגיבוב מאפיינים ב-*d* = 32 לכיסוי הזה יש רצפה משלו של ‎0.0647 RMS, ולכן θ = ‎0.10 שווה ל-‎1.545 רצפות כיסוי ולא ל-‎0.399 רצפות ציון.

## מה נטען ומה לא

**נטען.** באוסף הזה, עם המכשירים האלה, תחת הפרוטוקול הזה: רצפת הדגימה החוזרת של איבר הציון ניתנת למדידה, ניתנת לחיזוי אנליטי ב-⁦‖δ‖/√*d*⁩ כשהמקודד איזוטרופי (נמדד/חזוי ‎0.997 ו-‎1.001 בשני מכשירי הגיבוב; רצפת המקודד הסמנטי גבוהה פי ‎1.82 מהחיזוי האיזוטרופי) וגדולה מהאותות שאליהם היא מושווית ב-*d* = 32; סף פשוט השווה לנקודת חשיבות אחת מופעל מדגימה חוזרת בלבד בשיעור שאינו
מתיישב עם אפס; הדירוגים של הטריגרים מראים בין המכשירים רק מתאמי דרגות קטנים ולא מובהקים (ρ של ספירמן בין ‎−0.18 ל-‎0.14, *p* של תמורות ≥ ‎0.26);
ואף אחת מ-8 המערכות שנבדקו אינה מבטאת את הסף שלה ביחידות של הרצפה.

**לא נטען.** שסוכן בייצור *נלכד* בלולאה סגורה: המדידה הזו הופכת את ההשערה לניתנת לבדיקה, אך אינה מוכיחה אותה. שום דבר על
אניזוטרופיה של הטמעות, על hubness או על קו all-but-the-top אינו חדש כאן; סעיף 3 של המאמר מותח את הגבול הזה הפניה אחר הפניה.
המספרים הראשיים מחושבים תחת **תיקון מאוחר לנתונים** של המדד, והם חקרניים ולא נרשמו מראש. הביקורת היא מדגם נוחות ולא מפקד;
ה"אף אחד" שלה תחום בארבעה מונחי חיפוש, ו-LangChain, LlamaIndex ו-AutoGPT לא נסרקו. מכונה אחת, מודל הטמעה אחד בייצור, משפחת מקודדים
אחת, אוסף קפוא אחד: כל רווח סמך מותנה באוסף הזה.

**קפוא.** הקורפוסים נוצרו פעם אחת, בידי המנוע שננעל בשורת המנוע המתוקנת של הרישום המוקדם, ונקראים כבתים: גזירה מחדש אינה קוראת
לשום API. הטקסט הגולמי שיצר המופע שנמדד לעולם אינו מפורסם, רק נגזרות מספריות עם סכמה מחייבת, כשה-SHA-256 של כל מקור פרטי
מקובע במניפסט הריצה.

## המופע שנמדד

השאלה צמחה ממערכת פועלת: בסיס קוד פרטי של סוכן אוטונומי, שמכשיר האחזור שלו בייצור הוא מודל הטמעה מבוסס גיבוב מאפיינים עם *d* = 32,
ושקוד המקור שלו רושם רעש קוסינוס שנמדד של σ = ‎0.177 מול ‎0.108 ליום דעיכה אחד ו-‎0.100 לנקודת חשיבות אחת. המופע הזה
הוא **אישוש, לא העוגן**: מערך הבדיקה בסביבה נקייה במאגר הזה מודד ‎0.1795 לאותה משפחת מכשירים, בלי גישה לקוד הפרטי. המופע תורם
רק נגזרות מספריות לאחר הסרת מידע רגיש ([`data/frozen/instance-evidence/`](data/frozen/instance-evidence/), סכמה שמתירה רק שדות שאושרו מראש וחוסמת את הנתונים בכשל אימות
ב-[`schema/dataset_schema.md`](schema/dataset_schema.md)), שכל אחת מהן אושרה בבדיקה אנושית לפני החתימה. תוצר התוכנה הציבורי
הקודם של אותו מופע מאוחסן ב-[10.5281/zenodo.21764607](https://doi.org/10.5281/zenodo.21764607).

## שלמות

</div>

```bash
python3 scripts/verify_chain.py   # קוד היציאה = מספר אי-ההתאמות של הגיבוב
```

<div dir="rtl">

החותם שפורסם: ריצה `20260825T042253Z`, שורש `53ffd351b13d5203…`, ראש שרשרת `5c84bcfebad69c49…`; 68 קבצים ב-10 שלבים, כל שלב מקופל בבא אחריו,
כך שבית אחד ששונה בכל מקום משנה את הראש. המנגנון מתואר ב-[`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). החותם אינו מכסה את קובצי ה-README,
את האיורים ב-`assets/` ואת `tests_readme/`; אלה נבדקים בידי הבדיקה שקוראת את הנתונים החתומים, וה-CI מריץ אותה.

## מבנה

</div>

```text
docs/paper/              paper-final-en.{pdf,docx}, המאמר כפי שפורסם
docs/audit-receipts.md   קישורים קבועים וקומיטים מקובעים של 8 המערכות שנבדקו
code/                    מערך הבדיקה (מודלי הטמעה, טריגר, סטטיסטיקת תמורות), כלי ניתוח, calibrate.py
scripts/                 שרשרת מקור (בנייה, אימות), כלי להסרת מידע רגיש, מפרט סכמה, איורים
analysis/                ניתוח מאוחר לנתונים: מפרטים מילה במילה, סקריפטים מותאמים, תוצאות חתומות
tests/                   37 בדיקות: מערך הבדיקה, מספרים שפורסמו, נעילות הכיול (חתומות)
tests_readme/            הבדיקה שנועלת את מספרי ה-README ואת האיורים (מחוץ לחותם)
assets/brand/            באנר, כרטיסים ותרשים בחמש שפות, מצוירים בידי make_brand.py
assets/demo/             הקלטות מסוף (מחוץ לחותם: הן מדפיסות את החותם)
data/PREREGISTRATION.md  רישום מוקדם, חתום לפני כל שלב נתונים
data/AMENDMENT-*.md      תיקונים מאוחרים לנתונים: מחליפים, לעולם לא עורכים
data/frozen/             הקורפוסים והנגזרות לאחר הסרת מידע רגיש של המופע
output/                  ציונים, כיול ו-3 האיורים שפורסמו
runs/<id>/               manifest.json (שורש, ראש שרשרת, pip freeze, גיבובי מקור)
LICENSES/                Apache-2.0 (קוד), CC BY 4.0 (מאמר, איורים), הודעה על הראיה הקפואה
```

<div dir="rtl">

## תרומה, אבטחה, רישיון

[CONTRIBUTING.md](CONTRIBUTING.md) · [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) · [SECURITY.md](SECURITY.md) (דווחו על פגיעויות בפרטי);
תרגומי קובצי הקהילה נמצאים ב-[`docs/community/`](docs/community/). הקוד תחת [Apache-2.0](LICENSES/Apache-2.0.txt); טקסט המאמר והאיורים
תחת [CC BY 4.0](LICENSES/CC-BY-4.0.txt); ראיות מוקפאות שנוצרה בידי מודל תחת [הודעה משלה](LICENSES/FROZEN-EVIDENCE.md), לעולם לא תחת
מטריית ה-CC BY. סימן המעבדה אינו כלול ברישיונות האלה; ראו את [`NOTICE`](NOTICE).

## מחבר

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/brand/lab-lockup-dark.png">
  <img src="assets/brand/lab-lockup-light.png" width="300" alt="Codex Hash Research Laboratory">
</picture>

<div dir="rtl">

**Carlos Ulisses Flores**, Codex Hash Research Laboratory, Codex Hash Ltda., ברזיל.

</div>

[![ORCID](https://img.shields.io/badge/ORCID-0000--0002--6034--7765-a6ce39.svg)](https://orcid.org/0000-0002-6034-7765)
[![Website](https://img.shields.io/badge/web-ulissesflores.com-blue.svg)](https://ulissesflores.com)
[![Lattes](https://img.shields.io/badge/Lattes-6905246706890561-green.svg)](http://lattes.cnpq.br/6905246706890561)

<div dir="rtl">

## איך לצטט

צטטו את ה-DOI של הפרויקט ב-Zenodo, [`10.5281/zenodo.22112679`](https://doi.org/10.5281/zenodo.22112679): ה-DOI של המושג (כל הגרסאות),
שמפנה תמיד לגרסה האחרונה.

</div>

```bibtex
@software{flores_noisy_tv_measurement_channel,
  author    = {Flores, Carlos Ulisses},
  title     = {The Noisy TV in the Measurement Channel --- replication package},
  year      = {2026},
  publisher = {Codex Hash Research Laboratory},
  doi       = {10.5281/zenodo.22112679},
  url       = {https://github.com/ulissesflores/noisy-tv-measurement-channel}
}
```

<div dir="rtl">

מטא-נתונים קריאי מכונה: [`CITATION.cff`](CITATION.cff), [`codemeta.json`](codemeta.json), [`.zenodo.json`](.zenodo.json).

## מקורות יסוד

</div>

- Pathak, D., Agrawal, P., Efros, A. A., & Darrell, T. (2017). Curiosity-driven exploration by self-supervised
  prediction. *ICML*, PMLR 70, 2778–2787. <https://proceedings.mlr.press/v70/pathak17a.html>
- Burda, Y., Edwards, H., Pathak, D., Storkey, A., Darrell, T., & Efros, A. A. (2019). Large-scale study of
  curiosity-driven learning. *ICLR*. <https://arxiv.org/abs/1808.04355>
- Welty, C., Paritosh, P., & Aroyo, L. (2019). Metrology for AI: From benchmarks to instruments.
  <https://arxiv.org/abs/1911.01875>
- Joint Committee for Guides in Metrology (2008). *Evaluation of measurement data: Guide to the expression of
  uncertainty in measurement* (JCGM 100:2008).
  <https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf>
- Currie, L. A. (1968). Limits for qualitative detection and quantitative determination: Application to radiochemistry.
  *Analytical Chemistry*, 40(3), 586–593. <https://doi.org/10.1021/ac60259a007>
- Jacobson, N. S., & Truax, P. (1991). Clinical significance: A statistical approach to defining meaningful change in
  psychotherapy research. *Journal of Consulting and Clinical Psychology*, 59(1), 12–19.
  <https://doi.org/10.1037/0022-006X.59.1.12>
- Mu, J., Bhat, S., & Viswanath, P. (2018). All-but-the-top: Simple and effective postprocessing for word
  representations. *ICLR*. <https://arxiv.org/abs/1702.01417>
- Bates, S., Candès, E., Lei, L., Romano, Y., & Sesia, M. (2023). Testing for outliers with conformal p-values. *The Annals
  of Statistics*, 51(1), 149–178. <https://doi.org/10.1214/22AOS2244>
- Haber, S., & Stornetta, W. S. (1991). How to time-stamp a digital document. *Journal of Cryptology*, 3(2), 99–111.
  <https://doi.org/10.1007/BF00196791>
- Laurie, B., Langley, A., & Kasper, E. (2013). *Certificate Transparency* (RFC 6962).
  <https://doi.org/10.17487/RFC6962>
