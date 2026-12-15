# התקנות ותלויות של HintLab

הקבצים נבדקו במחשב Mac עם Apple Silicon, ‏Python 3.13.5. פורטל התצוגה עובד עם
הספרייה הסטנדרטית של Python; המודלים דורשים את התלויות שלהלן.

## מה הותקן מאז קבלת הקבצים

| חבילה | גרסה שנמצאה בסביבת הפרויקט | שימוש |
|---|---|---|
| typesafe-sdk | 0.7.6 | חיבור ל־JEV דרך TypeSafe |
| torch | 2.15.0 | PyTorch עבור SmartBERT ומודלים מקומיים |
| transformers | 5.24.1 | טעינת מודלים וטוקנייזרים |
| pandas | 3.1.1 | נדרש במודול חילוץ מאפייני הפונקציות |

אלה ארבע החבילות שהותקנו ישירות לפי פקודות ההתקנה בתהליך העבודה. תלויות כמו
numpy, huggingface_hub, tokenizers, safetensors, pydantic ו־httpx2 נוספו באמצעות pip.
`requirements-hintlab.lock.txt` הוא צילום של **כל הסביבה הנוכחית**; אין להסיק שכל
חבילה בו הותקנה דווקא במהלך השיחה. pip ו־setuptools אינם כלולים בצילום הנעול.

## מה כבר היה במחשב או מגיע עם הפרויקט

- Node.js ‏25.2.1 ו־npm ‏11.6.2 נמצאו במחשב. הם לא הותקנו כחלק מבניית הפורטל.
- `@solidity-parser/parser` ‏0.20.2 נמצא במטמון המקומי. במחשב חדש אפשר להתקינו
  מקומית בתיקיית הפרויקט; אין להעתיק נתיב מטמון של משתמש אחר.
- SQLite ו־HTTP server מגיעים עם התקנת Python שנבדקה. לא הותקנו Flask, FastAPI,
  PostgreSQL, React או שרת ענן עבור הפורטל.
- הגדרות SVG של Lucide ‏0.468.0 מצורפות בקוד. אין התקנת npm עבור האייקונים אצלכם.
  הרישיון מופיע ב־`THIRD_PARTY_NOTICES.md`.
- משקולות **SmartBERT-v3 המאומן** (`trained_smartbert/model.safetensors`, כ־249 MB, ‏`bfloat16`)
  מאוחסנות ב־Git LFS ויורדות באמצעות `git lfs pull` (על CPU הן מומרות אוטומטית ל־`float32`).
  משקולות של שאר המודלים יורדות מ־Hugging Face בעת טעינה; הן קובצי מודל ומטמון ואינן
  חבילות pip שמופיעות ב־requirements.
- Playwright שימש לבדיקות ממשק בסביבת בדיקה נפרדת. הוא **אינו דרישה** להפעלת
  הפורטל או ניסויי המודלים. Chrome אינו מותקן על ידי קוד הפרויקט.

## התקנה במחשב חדש

יש להשתמש בסביבה וירטואלית של המחשב החדש. לא מעתיקים את `.venv` מהמחשב המקורי.

ב־macOS או Linux, מתוך תיקיית הפרויקט:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-hintlab.txt
```

ב־Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-hintlab.txt
```

לשחזור מפורט של סביבת Mac שנבדקה אפשר להתקין במקום זאת את
`requirements-hintlab.lock.txt`. מערכות הפעלה ו־GPU שונים עשויים לדרוש wheel אחר
של PyTorch. במחשב Windows/Linux עם CUDA יש לבחור את ההתקנה המתאימה לפי
[הוראות PyTorch](https://pytorch.org/get-started/locally/), ולא להניח שחבילת Mac מתאימה.

עבור פיצול AST, לאחר התקנת Node.js, מתוך תיקיית הפרויקט:

```sh
npm install --no-save --package-lock=false @solidity-parser/parser@0.20.2
```

ה־splitter מחפש תחילה `node_modules/@solidity-parser/parser`. בהיעדר המפרש הוא
יכול לעבור למסלול regex הקיים. לשחזור ניסויים רצוי להשתמש באותה גרסת parser.

## גבולות הסביבה שנבדקה

המסלול שנבדק בהפעלה אמיתית הוא JEV ו־SmartBERT. שאר תשעת המודלים משתמשים
בחיבורים שונים, וחלקם דורשים הרשאות Hugging Face, זיכרון מתאים או חבילות נוספות
כגון accelerate, gliner2 או ספריית Clef. הרשימה הבסיסית אינה התחייבות שכל עשרת
המודלים יעבדו באותה חומרה ללא התקנות נוספות.

מפתחות API מגדירים בקובץ `.env` מקומי או במשתני סביבה. אין לשלוח אותם בצ'אט,
לצרף אותם למסמך או להעלות אותם ל־Git. הפורטל עצמו לא זקוק למפתח API.
