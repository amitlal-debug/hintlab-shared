# HintLab VPD9 — מסירה לביקורת עצמאית של ChatGPT

תאריך: 5 בדצמבר 2026, Asia/Jerusalem. גרסת מימוש: `vpd9-0.3.0`.

## 1. ההכרעה הנוכחית

**GO לחיבור טכני מבודד בלבד; NO-GO לניסוי מדעי.**

הורדו נתונים אמיתיים ברמת קובץ, תיוג ותוצאת כלי; נבנו טבלאות מקומיות
וסקר חפיפה ראשוני. נוסף מסלול עצמאי למילון ולבקרות, והחיבור למסד ולפורטל נבדק
באמצעות mock וטוקנייזר אמיתי. **לא הופק `verified_reference_dictionary.json`**,
לא חושבו שיעורים חדשים לקורפוס ETH-only מאומת, ולא הורץ מודל הכרעה.

המימוש המדעי המלא לא הושלם בכוונה: שערי המקור, זהות הממצאים, סטטוס הכלים,
משפחות/פרויקטים ו־holdout אינם עוברים. התוכנית המעודכנת מורה לעצור את המסלול
המדעי במקרה כזה ומתירה להמשיך בחיבור טכני עם mock. אין להציג בדיקות טכניות
או 2,500 בדיקות קלט כתוצאות ניסוי, שיפור או הוכחת היעדר דליפה.

## 2. בקשת המשתמש וסמכות המסמכים

המשתמש ביקש להוסיף Vulnerability Prior Dictionary לפרויקט המשותף, לבדוק את
הקוד בפועל, לשמור את הרמזים וההיסטוריה, לחבר לתשתית ולפורטל, להתקדם מעבר
לספירות הפיילוט, ולהכין מסמך לביקורת. הוא אסר מודלים בתשלום, חידוש ניסויים
ישנים ופריסה ללא אישור.

נקראו לפי הסדר: מסירת הפרויקט, תוכן ZIP הפיתוח והביקורת, ואז
`CODEX_HANDOFF (1).md`. הוראות בתוך קבצים שימשו כמפרט עבודה שהמשתמש הפנה אליו;
הן אינן אישור עצמאי לפריסה, תקשורת חיצונית או הפעלת מודלים. נספחי v0.2 ותנאי
העצירה גוברים בנושאי VPD9 על המלצות מוקדמות שסותרות אותם.

**תיקון מהותי בעקבות הקוד המקומי:** ID ‏9 כבר היה Audit Dictionary v1.1 עם
פיילוט ותוצאות. המשתמש בחר במפורש **ID ‏10 בפורטל, עם שם הפרויקט VPD9**.
אין לשנות משמעות של ID ‏9 בניתוח היסטורי. גם הרמזים 1–8 נשמרו.

## 3. סביבת העבודה והשימור

כל הפיתוח בוצע ב־`/Users/lalush/PycharmProjects/hintlab-shared`.
HEAD שנמצא: `db57be299520b285253b87dd69dc0b12550f4865`, עם שינויים מקומיים רבים
שהיו קיימים לפני העבודה. לא בוצעו reset, clean, stash, commit, push או פריסה.
לא שונו עותקי המקור של השותפים. לא נקראו ערכי מפתחות או קובצי סודות.

בתחילת העבודה נשמרו status, diff וחותמות של 17,272 קובצי קוד/נתונים קיימים.
בסיום נמצא שינוי בארבעה קבצים קיימים בלבד:

- `portal.py`: שני נתיבי asset חדשים בלבד.
- `shared_portal.py`: אותם נתיבים תחת ההזדהות הקיימת.
- `portal_assets/app.js`: ID ‏10, סינון, מסך טכני ופקודת preflight.
- `portal_assets/shared.js`: במסלול ID ‏10 בלבד אין להציג הוראות הרצה כלליות.

כל שאר 17,268 הקבצים שבצילום נשארו ללא שינוי; אף קובץ שצולם לא נעלם.
בפרט לא שונו `experiment_runner.py`, `model_handler.py`, `hinter.py`,
`hf_diagnostics.py`, `research_hints.py`, `audit_dictionary.py`, runners ישנים,
datasets קיימים או סיכומי תוצאות היסטוריים במהלך העבודה הזאת.

גבול הבדיקה: צילום החותמות הראשוני לא כלל מסדי נתונים תחת `.hintlab`.
אין לטעון שנערכה השוואת hash לפני/אחרי לכל DB היסטורי. המסלול החדש השתמש
במסד mock חדש ובמסדי בדיקה זמניים בלבד, ולא פתח DB ניסוי קודם.

## 4. מה נמצא בנתוני המקור

המקורות הציבוריים הורדו כנתונים בלבד, בלי הרצת Solidity, התקנת קוד מקור
מהמאגרים או שימוש ב־API בתשלום. ה־commits קובעו:

| מקור | commit |
|---|---|
| [DAppSCAN](https://github.com/InPlusLab/DAppSCAN/tree/66a56619c44770e05c2db600fa6468115ff0dcd5) | `66a56619c44770e05c2db600fa6468115ff0dcd5` |
| [SmartBugs Wild](https://github.com/smartbugs/smartbugs-wild/tree/91ec17573d3e0f42cc7d4a6d2883b941901c26e5) | `91ec17573d3e0f42cc7d4a6d2883b941901c26e5` |
| [SmartBugs results](https://github.com/smartbugs/smartbugs-results/tree/f7b1728df62740f7e043f8f86645ad3a60465793) | `f7b1728df62740f7e043f8f86645ad3a60465793` |

### DAppSCAN

נמצאו 948 קובצי JSON של תיוגי מקור, עם 1,646 רשומות SWC, והורדו כל 948 קובצי
Solidity המקושרים. בכל אובייקט JSON נמצאו `filePath` ו־`SWCs`; בכל רשומת SWC
נמצאו מחרוזות `category`, `function`, `lineNumber`.

ספירות הקטגוריות החיוביות משחזרות את הספירות שב־CSV הפיילוט, כולל 138 תיוגי
SWC-107. זהו שחזור של **תיוגי קבצים**, ולא הוכחה ל־1,646 ממצאי דוח ייחודיים.
למשל, אותה בעיה בדוח יכולה להתייחס למספר קבצים. לא הומצא finding ID כדי לעקוף
זאת: `record_id` הוא מיקום תיוג יציב, `finding_id` ריק ו־`report_identity` ריק.
שם תיקיית הפרויקט נשמר בנפרד ומסומן כראיה חלקית בלבד.

לא נמצאו בסכמה הזאת chain ID, כתובת פריסה, linkage בין קובץ לפריסה, מזהה issue
או מזהה דוח חד־משמעי. לא הושלם join אל דוחות/טבלת XLSX. כל 948 הקבצים מוחרגים
מ־strict inclusion. המאמר ההיסטורי שמצוטט בחבילה מדווח מכנה אחר; לא אוחדו
גרסאות המאמר וה־README, והפער בממצאי דוח ייחודיים נשאר פתוח.

עץ Git הראשי של DAppSCAN נחתך בתשובת GitHub. עץ SWCsource נפרד הוחזר מלא,
וכל 948 קובצי התיוג נבדקו מול Git blob IDs שלו. 817 מהמקורות המקושרים ניתנים
גם לבדיקה מול עץ ה־Git הזמין; ל־131 אין blob ID באותו inventory חתוך. לכולם
נשמרו URL בגרסה קבועה ו־SHA256 מקומי. אין לטעון שכל 948 המקורות אומתו מול עץ
Git מלא.

### SmartBugs Wild ותוצאות

| יחידה | ספירה מקומית |
|---|---:|
| קובצי Solidity בארכיון המקור | 47,398 |
| שורות בקובץ המטא־דאטה המקורי | 972,975 |
| מקורות מקומיים עם מטא־דאטה | 47,398 |
| כתובות בטבלת התוצאות | 47,451 |
| חיבור source↔result מוצלח | 47,331 |
| כתובות תוצאה ללא קובץ מקור | 120 |
| קובצי מקור ללא רשומת תוצאה | 67 |
| רשומות כלי אחרי הרחבת maps | 329,896 |

המטא־דאטה כולל address, מספר עסקאות, תאריכים, md5, compiler_version, שם ויתרה.
אין להשתמש במספר שורות המטא־דאטה כמכנה קורפוס קוד המקור. כל קובץ מקור Wild
נבדק מול blob ID בעץ Git המלא של ה־commit המקובע. קובצי tar נקראו כנתונים;
לא חולצו נתיבים לא מהימנים למערכת הקבצים ולא הורץ תוכנם.

תיעוד Wild המקובע מציין בחירה מ־Ethereum BigQuery והורדת מקור מ־Etherscan.
שם קובץ הכתובת מקשר מקור לכתובת לפי תהליך האיסוף של המחברים. chain_id=1
בטבלת המקורות מציין את **טענת האיסוף של המקור**; זו אינה בדיקת RPC/bytecode
עצמאית חדשה. גרסאות המהדר הן מטא־דאטה upstream, לא תוצאות קומפילציה שביצענו.
זהות פרויקט של רוב כתובות Wild אינה ידועה.

ב־`results_wild.json` יש `tools`, ובכל כלי `vulnerabilities` ו־`categories`.
הוא אינו grid מלא של תשעה כלים לכל כתובת. חסרים בו סטטוס הרצה, timeout,
כשל קומפילציה, קטגוריות נתמכות וגרסת כלי. לכן כל `run_status` ו־
`category_support` בסכמת היצוא החדשה מסומנים unknown, ו־tool_version ריק.
מפת קטגוריות upstream נשמרת ללא המרה מומצאת מ־DASP ל־SWC, עם commit כמזהה
גרסה. מפות ריקות אינן negative labels.

ה־README מפנה לנתוני raw לכל כלי; **לא הושלם ingest של מלוא הלוגים האלה**.
זו משימת המשך מוגדרת, ולא טענה שהמידע אינו ניתן להשגה. מכנים של ניתוחים
מוצלחים לא חושבו. גם שיעורי union/full-cohort לא חושבו מתוך הקורפוס הלא כשיר.

## 5. סקר חפיפה וכפילויות

הסקר קרא קוד בלבד מתוך 500 קובצי Ben500, הכוללים את Dev250, וגם 16,670 קבצים
בתיקיית ההערכה הישנה `only contracts`. הוא לא קרא truth, category או prediction
לצורך השוואת מקורות. במנגנון preflight/mock נשלפות תוויות מקוריות לצורך
אחסון תואם סכמה; הן אינן נמסרות למחולל רמז או ל־mock backend.

- 947 שורות מקור תואמות בבייטים למקורות ההערכה.
- 1,016 שורות מקור תואמות בזהות טוקנים לאחר הסרת הערות ורווחים.
- הספירות חופפות; אין לחבר אותן או לפרשן כמספר חוזים עצמאיים שנחשפו.
- 12 מקורות לא נורמלו ונשארו unknown.

| מקור | מקורות ייחודיים raw | עותקים עודפים raw | מקורות ייחודיים lexical | עותקים עודפים lexical |
|---|---:|---:|---:|---:|
| DAppSCAN | 936 | 12 | 918 | 30 |
| Wild | 47,398 | 0 | 46,973 | 413 |

הסורק הלקסיקלי שומר מחרוזות, escape sequences, אופרטורים וגבולות טוקנים.
הוא מסנן זהות טוקנים; אינו מאמת את דקדוק Solidity המלא או שקילות סמנטית.
נבדק כלי המשפחות הקיים `normalize_solidity_families.cjs`, והוא נשאר ללא שינוי.
**לא הושלמה הרצת AST משפחתית על כל קורפוס הרפרנס**, לא הושלמה סגירת פרויקטים
מלאה, ולא נבחר holdout חדש. Ben500/Dev250 כבר חשופים ואינם holdout.

לא סומנו יתר הרשומות כעצמאיות משום שלא נמצאה התאמה מדויקת. בפועל כל 48,346
רשומות המקור נשארות strict_eligible=False, והקורפוס כולו בהסגר מחישוב שיעורים.
`overlap_audit.json` כולל רשימת ההתאמות המלאה ומגבלות; תקציר הפורטל אינו כולל
קוד או רשימת מזהים מלאה.

## 6. שערים והגדרות מדעיות

שערי המימוש: source_lineage, mainnet_source_linkage, issue_identity,
tool_success_coverage, evaluation_project_family_exclusion, holdout_reserved.
רק source_lineage הוצהר עובר ברמת ארכוב/עקיבות לגרסאות; יתר השערים false.
source_lineage אינו מוכיח פריסה, תווית נכונה או representativeness.

`load_verified` דורש סכמת row-level, סטטוס verified_eth_corpus, aggregate_pilot=False,
כל השערים true, קובצי artifacts וחותמות תואמות, וגם digest שמוקפא מחוץ לקובץ.
שינוי מחרוזת status בפיילוט אינו מאפשר את טעינתו. לא קיים בריצה הזאת קובץ
שנמצא כשיר לפונקציה הזאת.

גבול חשוב לביקורת: זהו validator של manifest ושלמות קבצים, **לא attestation
מדעי עצמאי**. אדם שיכתוב בכוונה manifest חדש, gates לא נכונים, קבצי ראיה
מזויפים ו־digest חדש יכול לשקר ל־validator. נדרשת ביקורת תוכן ראיות לפני
הקפאה. אין לטעון שחותמת קובץ או bool ב־JSON מוכיחים תקפות מדעית.

להמשך, יחידות הספירה חייבות להיות נפרדות:

1. Audit label-assignment share: כל הצמדים הייחודיים issue×category במכנה;
   בנפרד מספר issues ייחודיים ו־multi-label findings. file annotations אינם
   finding IDs. פונקציית הבדיקה דוחה finding חסר זהות.
2. שיעור התראה לכל tool/version/category: רק ניתוחים מוצלחים עם תמיכה
   מאומתת בקטגוריה במכנה. timeout/unsupported/missing אינם clean. helper
   דוחה ערבוב כלים/גרסאות וכפילויות run.
3. full-cohort flag fraction יוצג בנפרד ורק עם הגדרת union/coverage מפורשת.

אין pooling בין מקורות, אין conditional V2/V3 בשלב הזה, ואין טענה ל־true
prevalence או לשכיחות Ethereum הנוכחית. אף רווח סמך עתידי לא יבטל הטיות
איסוף, דיווח, כיסוי כלי או תיוג.

## 7. החיבור הטכני

נוספו המודולים `vpd9/core.py`, `vpd9/corpus.py`, `vpd9/study.py` ושלושה CLI:
`acquire_vpd9_sources.py`, `prepare_vpd9_corpus.py`, `run_vpd9.py`.

המסלול החדש עצמאי; לא נוסף ענף legacy ל־hinter ולא שונה ה־runner ההיסטורי.
מחולל הרמז מקבל source ו־FrozenConfig בלבד, יחד עם מונה טוקנים חובה.
אין בו פרמטר label, contract ID, filename או קטגוריית target. V1 הוא טקסט
גלובלי קבוע; בדיקות החלפת קוד/label/project משאירות את הפרומפטים זהים.

הפיילוט המקורי נשמר בנפרד ב־`knowledge/vpd9/pilot`, עם CSV byte-identical.
SHA256 של ה־CSV נשאר
`39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf`.
לא שונה hash צפוי כדי להעביר בדיקה. ה־JSON מופק מהחבילה המשוחזרת וטעינתו
נבדקת מול כל ספירות CSV, המכנים, rates, סוגי metrics, version ו־status.
הוא זמין רק במסלול mock/preflight עם opt-in טכני מפורש.

לכל מקור נבנות חמש תצורות: baseline, neutral, categories, rates, permuted.
ה־permutation משתמש ב־seed קבוע 20261205 ומזיז רשומה מלאה של
count/denominator/rate/unit, לא שדות בנפרד. המקורות אינם מעורבבים.
הטקסט הניטרלי נבנה לאותו wrapper ואורך מקורב. הפרשי האורך שנמדדו: ‎−7 או ‎−6
טוקנים. category-only קצר יותר במכוון, ולכן אינו length-matched נוסף.
כל הבקרות פעילות; אין הוכחה שהטקסט הניטרלי חסר השפעה.

נשמרים פרומפט מלא, messages, hash, סוג/גרסת רמז, seed, קטגוריות נבחרות,
token counts, residuals, מקור, שגיאות ו־latency של mock. במקרה שגיאה prediction
נשאר None. לא מופק verdict נקי ולא hint ריק כתחליף לשגיאה.

ה־CLI מאפשר רק preflight ו־mock; קריאה ל־run עם mode מדעי נדחית לפני טעינת
טוקנייזר או backend. **runner של חיזוי מדעי אמיתי אינו ממומש/מאופשר כעת**.
אין fallback אוטומטי ל־API או למודל אחר. אין קריאות sync במסלול הזה.

## 8. טוקנייזר, קלטים ובדיקות mock

נעשה שימוש ב־Qwen/Qwen2.5-Coder-3B-Instruct tokenizer, revision
`488639f1ff808d1d3d0ba301aef8c11461451ec5`, מתוך cache בלבד. לא נטענו
משקולות. הוראות generation במניפסט הן תצורת הניסוי המתוכננת, לא תיעוד של
generation שבוצע: split_roles, greedy, repetition_penalty=1, max_new_tokens=8.

הפרומפט נבנה דרך `hf_diagnostics.format_input` הקיים. בנוסף למגבלות הקיימות
נבדק prompt_tokens+8<=4096. מונה הרמז מודד את metadata wrapper עד 650 טוקנים.
קוד מעל 12,000 תווים, חריגת טוקנים או היעדר קוד מלא נדחים בלי חיתוך.

הטקסט המלא של 37 קטגוריות DAppSCAN נמדד ב־896 טוקנים ונדחה. המסלול הטכני
משתמש ב־13 הקטגוריות שנקבעו כבר בחבילת הפיילוט המקורית, בלי בחירה לפי תוצאות.
המילון המקורי המלא נשמר. זוהי בחירת תצוגה טכנית, לא הוכחה לבחירה מדעית אופטימלית.

תוצאות preflight על כל Dev250:

- 250 מקורות קיימים × שני מקורות רפרנס × חמש תצורות = 2,500 פרומפטים.
- טווח אורך הפרומפטים: 95–735 טוקנים, לפני reserve של 8.
- רמזי DAppSCAN: עד 359 טוקנים; SmartBugs: עד 246.
- אפס חיזויים, אפס קריאות API, אפס ציוני yes/no שהופקו.

בדיקת mock נפרדת על שני מקורות יצרה 20 קריאות mock ו־8 ניסויי DEMO מקומיים.
נשמרו 32 שורות DB משום שכל baseline סינתטי משותף לארבע השוואות בכל מקור.
אין לפרש 32 שורות כ־32 קריאות עצמאיות או את פלט ה־mock כביצועי Qwen.
השדה actual_model_calls נשאר 0 ושם המודל בפורטל מציין MOCK במפורש.

בנפרד הועברו שמונת chunks של אותו DB דרך `snapshot_chunks`, validator ו־
`Store.ingest` הקיימים אל מסד SQLite זמני מקומי. נמצאו 8 ניסויי metadata_types=[10]
ו־32 שורות; retry חוזר היה idempotent. לא הייתה תקשורת עם Render או PostgreSQL
חי. זו בדיקת תאימות לסנכרון הקיים, לא סנכרון לאתר בפועל.

## 9. תצוגת הפורטל

נוספו ID ‏10, דף `/vpd9.html` ו־`/vpd9-summary.json`. סטטוס חסום גלוי במפורש.
המסך מכין פקודת preflight בלבד; אין אפשרות להפעיל חיזוי בתשלום או לחדש ריצה.
בדפי הפורטל המשותף נשמר מנגנון ההזדהות הקיים; בקשה לא מזוהה מנותבת להתחברות.

בוצעה בדיקת דפדפן בפורטל **מקומי** על DB ה־mock הנפרד: בחירת ID ‏10,
הפקודה, אזהרת הסטטוס וקישור דף המקורות נצפו בפועל. נשמרו screenshots.
לא נבדקה פריסה חיה, ולא נטען שהאתר או מחשב השותף כבר עודכנו.

## 10. הבדיקות ומה הן אינן מוכיחות

שחזור החבילה המקורית: 12/12 בדיקות unittest עברו לאחר build_dictionary.
בדיקות הפרויקט: 84 בדיקות עברו, כולל 13 בדיקות VPD9 ובדיקת assets מורשים.
נבדקו פיילוט חסום, שינוי status, SHA פגום, כל שער חסר, שיבוש CSV/rate,
שימור מחרוזות וטוקנים, multi-label ו־duplicate run, timeout/unsupported,
permutation דטרמיניסטי, neutral/category controls, חריגת תקציב, full prompt,
invariance תחת שינוי תווית/פרויקט, source hash, mock backend error ללא verdict,
DEMO schema והזדהות דפי הפורטל. JavaScript עבר node --check.

במהלך הרצת כל הסוויטה התגלתה אינטראקציה עם בדיקות legacy המשחזרות
sys.modules: import עצל ראשון של NumPy/PyTorch בתוך snapshot גרם לשגיאת
initialization חוזר בתהליך. בדיקות VPD9 מעמיסות כעת את AutoTokenizer ותלויותיו
לפני snapshots אלה. לא שונו בדיקות legacy כדי להסתיר את הכשל. ההרצה הסופית
עברה בתהליך אחד. טעינת תלות Python אינה טעינת משקולות או inference.

הבדיקות אינן מאמתות exploitability, קשר לפריסה, תוויות אמת, חדשנות, הכללה,
היעדר חפיפת AST או איכות חיזוי. לא בוצע אימות פריסה על EVM.

## 11. מה עדיין נדרש לפני ניסוי אמיתי

1. להשלים report/project/issue join עבור DAppSCAN וראיית מקור־לפריסת chain 1.
   ממצא שאינו ניתן להוכחה נשאר בחוץ, גם אם שם הפרויקט מוכר כ־Ethereum.
2. לבצע ingest של raw SmartBugs runs, לקבע גרסאות כלי ותמיכת קטגוריות,
   ולשמר timeout/compile failure/unknown. לא להחליף זאת ב־summary הנוכחי.
3. להשלים lexical+AST+family/project closure מול כל המקורות שכבר הוערכו.
   מקורות Ben500 קצרים וחסרי provenance מחייבים טיפול מפורש בחוסר ההקשר.
4. להגדיר ולשמור holdout חדש ולא חשוף, מופרד בפרויקטים/משפחות, לפני freeze
   של מילון סופי. אין לקרוא את תוויותיו לצורך פיתוח או בחירת קטגוריות.
5. לחשב לכל מקור את יחידות הספירה והמכנים המתאימים מתוך השורות הכשירות,
   עם חריגות וחסרים. רק אז ניתן להפיק מילון frozen ולבקר את תוכנו.
6. להשלים ולבקר runner מדעי חדש עם אותו קוד/קוהורט, model revision,
   preprocessing, prompt roles ו־decoding בין התצורות, ורוטציה מוקפאת של סדר
   התצורות. סדר preflight הנוכחי אינו מימוש של randomization לניסוי אמיתי.
7. להקפיא תוכנית השוואות ומדדים לפני חשיפת holdout: positive F1, macro-F1,
   MCC, recall, FPR, accuracy, coverage, paired intersection, fixes/harms,
   bootstrap מזווג באשכולות פרויקט כשיש לכך בסיס, McNemar ותיקון ריבוי
   השוואות. השוואות המקורות יהיו כנגד הבקרות שלהן.
8. חילוץ ציוני first-token אפשרי רק אחרי בדיקת verbalizers/טוקניזציה. אלה
   אינם calibrated probabilities. AUROC/AUPRC לא יומצאו ל־JEV או ל־mock.
   rarity groups ו־rare-category recall דורשים תוויות מתאימות ותמיכה ידועה
   שהוגדרו מראש. אין להניח שרמז קבוע גורם רק להזזת סף; יש לבדוק זאת.

לא מומשו עדיין ניתוח paired bootstrap/McNemar חדש, דירוג/threshold חדש,
rare-category readout או טיפול multiplicity במסלול VPD9, מפני שלא קיים ניסוי
מדעי כשיר. אין להציג helpers קיימים בפרויקט כתוצאות VPD9 שלא חושבו.

## 12. שאלות לביקורת עצמאית

בבקשה בדוק את המימוש עצמו ואת הראיות, ולא רק את טענות המסמך:

- האם ההפרדה בין file annotations, findings ייחודיים, label assignments,
  חוזים ו־tool runs נשמרת בכל הסכמות והתצוגות?
- האם נשאר מסלול שמקדם pilot ל־scientific באמצעות שינוי JSON או עוקף hash?
- האם תנאי ה־manifest מספיקים כבדיקת שלמות, והאם ברור שאינם אימות מדעי עצמאי?
- האם lexer token identity שמרני מספיק, מה false matches/misses שלו,
  ואיך צריך להרחיב את ה־AST/project screen בלי לטעון שקילות סמנטית?
- האם שדות chain evidence ו־report identity מספרים רק מה שהמקור מוכיח?
- האם סיכום חסר של כלים עלול עדיין להפוך ל־clean במקום כלשהו?
- האם תצוגת הפיילוט, בחירת 13 קטגוריות ואורכי הבקרות מונעים פרשנות מטעה?
- האם source+FrozenConfig באמת מבודדים את hint מתוויות, IDs ושמות קבצים?
- האם השימוש ב־DEMO, baseline reuse, actual_model_calls=0 ושמות mock מספיק
  כדי למנוע ערבוב עם תוצאות אמיתיות בפורטל וביצוא?
- האם נשמרו כל משמעויות IDs והנתונים הקודמים?
- מהן המשימות המינימליות הנדרשות כדי לעבור כל שער, בנפרד לכל מקור?

החזר ממצאים לפי חומרה עם ראיות/קובץ/פונקציה, הבחנה בין פגם מוכח וסיכון שלא
אומת, והמלצת GO/NO-GO נפרדת לפיילוט טכני ולניסוי מדעי. אין להסיק שיפור או
חדשנות מהצלחת הבדיקות. אין בבקשת הביקורת אישור לפריסה או להרצת מודלים.

## 13. מיקומי ראיות ופקודות שחזור

כל הנתיבים הבאים יחסיים לשורש הפרויקט, אלא אם צוין אחרת.

- `knowledge/vpd9/source_manifest.json`: snapshot ציבורי מצומצם של העקיבות והחסמים.
- `docs/VPD9_SOURCE_SCHEMA_AUDIT.md`: סכמה, joins, licensing ומגבלות.
- `.hintlab/vpd9-development-20261205/sources/`: הארכיון המקומי של המקורות.
- `.hintlab/vpd9-development-20261205/frozen-row-level-v03/`: התוצר הקובע:
  reference_contracts.csv, audit_findings.csv, tool_runs.csv, overlap_audit.json,
  duplicate_audit.json, source_files_manifest.json, source_manifest.json.
- `.hintlab/vpd9-development-20261205/dev250-preflight/`: 2,500 פרומפטים ומניפסט.
- `.hintlab/vpd9-development-20261205/mock-integration/`: DEMO DB ו־20 רשומות mock.
- `.hintlab/vpd9-development-20261205/offline-shared-ingest.json`: בדיקת ingest מקומית.
- `.hintlab/vpd9-development-20261205/tests-acceptance.log`: לוג בדיקות סופי.
- `.hintlab/vpd9-development-20261205/preservation_report.json`: בדיקת שימור קבצים.
- `.hintlab/vpd9-development-20261205/vpd9-only.patch`: השינוי הנקי בארבעת
  קובצי הפורטל, יחסית למצב המקומי שלפני העבודה, ולא יחסית ל־HEAD הישן.
- תיקיות `row-level` ו־`row-level-complete` באותו workspace הן תוצרי ביניים;
  הראשונה נוצרה בזמן השלמת הורדת מקורות. **אין להשתמש בהן כתוצר קובע**.

פקודות אלה מיועדות לתיקיות חדשות; ה־CLI מסרב לדרוס תוצר קיים:

```sh
cd /Users/lalush/PycharmProjects/hintlab-shared
python3 scripts/acquire_vpd9_sources.py --output .hintlab/NEW-vpd9-sources
python3 scripts/prepare_vpd9_corpus.py --sources .hintlab/NEW-vpd9-sources --output .hintlab/NEW-vpd9-rows
.venv-models/bin/python scripts/run_vpd9.py --mode preflight --allow-pilot-technical --dictionary knowledge/vpd9/pilot/vulnerability_priors.json --num-contracts 250 --output .hintlab/NEW-vpd9-preflight
.venv-models/bin/python scripts/run_vpd9.py --mode mock --allow-pilot-technical --dictionary knowledge/vpd9/pilot/vulnerability_priors.json --num-contracts 2 --output .hintlab/NEW-vpd9-mock
.venv-models/bin/python -m unittest discover -s tests -v
node --check portal_assets/app.js
node --check portal_assets/shared.js
```

acquire משתמש ב־curl עם TLS verification וב־commits קבועים; אין לשנות pins
כדי לעקוף כשל. נתוני המקור אינם מצורפים ל־Git או למסמך זה: נשמרים רישיונות
החוזים המקוריים, ואין להסיק רישיון כולל ל־DAppSCAN מהיותו ציבורי.
במחשב ללא cache של הטוקנייזר, preflight נכשל במקום להוריד מודל או להחליף
טוקנייזר בשקט. בדיקת החבילה המקורית נשמרה בנפרד תחת תיקיית pilot בארכיון.

## 14. נספחי קוד וחותמות

בהמשך המסמך מצורפים קובצי המימוש והבדיקות החדשים במלואם, שינויי הפורטל
בלבד, manifest קובע, וסיכום אימות. אלה מאפשרים ביקורת קוד גם ללא גישה
למערכת הקבצים המקומית. קובצי המקור והנתונים הגדולים עצמם אינם מוטמעים;
חותמותיהם והסקריפטים מאפשרים למבקר בעל גישה למקורות לבצע שחזור עצמאי.

<!-- GENERATED_REVIEW_APPENDICES -->

## נספח א — אימות סופי

```json
{
  "status": "passed",
  "project_tests": 84,
  "original_pilot_tests": 12,
  "scientific_status": "blocked_scientific_gates",
  "actual_model_calls": 0,
  "remote_sync_calls": 0,
  "preflight_prompts": 2500,
  "mock_backend_calls": 20,
  "mock_database_prediction_rows": 32,
  "row_artifact_hashes_verified": 6,
  "row_counts_verified": true,
  "pipeline_hashes_verified": true,
  "preservation": {
    "preexisting_hashed_files": 17272,
    "changed_preexisting_files": [
      "portal.py",
      "shared_portal.py",
      "portal_assets/shared.js",
      "portal_assets/app.js"
    ],
    "missing_preexisting_files": [],
    "preserved_other_preexisting_files": 17268,
    "historical_database_hash_comparison": "not_available_initial_snapshot_excluded_dot_hintlab",
    "historical_databases_opened_by_vpd9": false
  },
  "python_data_pipeline": "3.10.11",
  "source_manifest_sha256": "389ee67ce025d913e948f53a1fcaf12d0a6c1d74713896c0aeb6c7d840775f26",
  "tokenizer_environment": {
    "python": "3.13.5",
    "transformers": "5.24.1",
    "tokenizers": "0.23.3",
    "torch": "2.15.0",
    "numpy": "2.5.5",
    "huggingface_hub": "2.5.0"
  }
}
```

## נספח ב — manifest הנתונים הקובע

```json
{
  "schema": "vpd9-row-level-v1",
  "version": "0.3.0",
  "status": "blocked_scientific_gates",
  "aggregate_pilot": false,
  "sources": {
    "DAppSCAN": {
      "repo": "InPlusLab/DAppSCAN",
      "commit": "66a56619c44770e05c2db600fa6468115ff0dcd5",
      "license": null,
      "default_branch": "main",
      "size_kb": 1144640,
      "root_tree_truncated": true
    },
    "smartbugs-wild": {
      "repo": "smartbugs/smartbugs-wild",
      "commit": "91ec17573d3e0f42cc7d4a6d2883b941901c26e5",
      "license": {
        "key": "apache-2.0",
        "name": "Apache License 2.0",
        "spdx_id": "Apache-2.0",
        "url": "https://api.github.com/licenses/apache-2.0",
        "node_id": "MDc6TGljZW5zZTI="
      },
      "default_branch": "master",
      "size_kb": 248543,
      "root_tree_truncated": false
    },
    "smartbugs-results": {
      "repo": "smartbugs/smartbugs-results",
      "commit": "f7b1728df62740f7e043f8f86645ad3a60465793",
      "license": {
        "key": "apache-2.0",
        "name": "Apache License 2.0",
        "spdx_id": "Apache-2.0",
        "url": "https://api.github.com/licenses/apache-2.0",
        "node_id": "MDc6TGljZW5zZTI="
      },
      "default_branch": "master",
      "size_kb": 556447,
      "root_tree_truncated": true
    }
  },
  "gates": {
    "source_lineage": true,
    "mainnet_source_linkage": false,
    "issue_identity": false,
    "tool_success_coverage": false,
    "evaluation_project_family_exclusion": false,
    "holdout_reserved": false
  },
  "counts": {
    "reference_contracts": 48346,
    "wild_sources": 47398,
    "wild_metadata_rows": 972975,
    "wild_sources_with_metadata": 47398,
    "wild_result_addresses": 47451,
    "wild_results_without_source": 120,
    "wild_sources_without_results": 67,
    "audit_file_annotations": 1646,
    "audit_unique_issues": null,
    "audit_annotation_categories": {
      "SWC-100": 75,
      "SWC-101": 204,
      "SWC-102": 115,
      "SWC-103": 105,
      "SWC-104": 116,
      "SWC-105": 42,
      "SWC-106": 3,
      "SWC-107": 138,
      "SWC-108": 36,
      "SWC-109": 1,
      "SWC-110": 7,
      "SWC-111": 11,
      "SWC-112": 12,
      "SWC-113": 30,
      "SWC-114": 86,
      "SWC-115": 8,
      "SWC-116": 65,
      "SWC-117": 4,
      "SWC-118": 3,
      "SWC-119": 34,
      "SWC-120": 23,
      "SWC-121": 3,
      "SWC-122": 5,
      "SWC-123": 14,
      "SWC-124": 9,
      "SWC-125": 4,
      "SWC-126": 9,
      "SWC-128": 103,
      "SWC-129": 22,
      "SWC-131": 51,
      "SWC-132": 2,
      "SWC-133": 3,
      "SWC-134": 12,
      "SWC-135": 291
    },
    "tool_export_rows": 329896,
    "eligible_strict_rows": 0,
    "dappscan_linked_source_files": 948,
    "dappscan_sources_verified_against_available_git_tree": 817
  },
  "blockers": [
    "DAppSCAN annotations lack unique report issue IDs and source-to-mainnet linkage.",
    "SmartBugs summary omits run status, tool revision and supported-category coverage; raw logs require separate ingestion.",
    "Evaluation project provenance and conservative AST family closure are unresolved.",
    "A new unexposed project/family-separated holdout has not been reserved."
  ],
  "rates_computed": false,
  "verified_dictionary_written": false,
  "artifacts": {
    "audit_findings.csv": "d9b36b8174b5cd6b0e3558e1dc0f632b0e20911e5374836be5e84be6c7c71239",
    "overlap_audit.json": "0f2a4df242fc887b5e8c45f4d44bdbffb84c8fafb71f7703fc44066b98a47b1a",
    "reference_contracts.csv": "ea82073d7254e4004629cbfa5d547fea5a05290925e65d16c0b99d5dcc61b1cf",
    "tool_runs.csv": "ad599feff12a04d3dbbc18f979a324b5970457e45b2e0a079582e6a2e54c6deb",
    "source_files_manifest.json": "998e70a06e6e722d7b9bda8bd4941020ed71388ac71129a0ccdf67f17c1eaa85",
    "duplicate_audit.json": "6e94acd1ef49789d931e8d79b4a06f4b5feaade2a98583393c490d5cb082c17e"
  },
  "input_archives": {
    "wild_source_tar_sha256": "4bcd16806c2c80850235742ab0ccf46646dd2de5f1319c9f9683bc5e2f7fe607",
    "wild_metadata_tar_sha256": "0136233a4998930e246c647492c5f79e290c84ff643237a3b8c4359986c5b7f2"
  },
  "license_note": "Wild Apache-2.0 excludes contract sources (original licenses retained). DAppSCAN license unknown in inspected root metadata; do not redistribute raw corpus.",
  "pipeline_fingerprints": {
    "corpus.py": "cadffebf98faed26f55d81b6821409ae0d73dddfb446197342bf73cbae7508ca",
    "core.py": "258f717c9dec9700e05263a29ed17352d40456e8c0b03a34a4d4489e666ae0d4"
  }
}
```

## נספח ג — חיבור מקומי לתשתית הסנכרון

```json
{
  "status": "passed",
  "local_mock_experiments": 8,
  "prediction_rows": 32,
  "chunks": 8,
  "retries_idempotent": true,
  "actual_model_calls": 0,
  "remote_sync_calls": 0,
  "note": "Existing snapshot validator and shared Store.ingest tested against temporary local database only."
}
```

## נספח ד — שינויי הפורטל ביחס לתחילת העבודה

```diff
--- a/portal.py
+++ b/portal.py
@@ -304,2 +304,3 @@
                 files.update({'/audit-dictionary.html':'audit-dictionary.html','/audit-dictionary-summary.json':'audit-dictionary-summary.json'})
+                files.update({'/vpd9.html':'vpd9.html','/vpd9-summary.json':'vpd9-summary.json'})
                 if parsed.path in files:
--- a/shared_portal.py
+++ b/shared_portal.py
@@ -152,2 +152,3 @@
         assets.update({'/audit-dictionary.html':'audit-dictionary.html','/audit-dictionary-summary.json':'audit-dictionary-summary.json'})
+        assets.update({'/vpd9.html':'vpd9.html','/vpd9-summary.json':'vpd9-summary.json'})
         if path in assets:
--- a/portal_assets/shared.js
+++ b/portal_assets/shared.js
@@ -35,2 +35,3 @@
   connection = function () {
+    if (setup.hints.includes('10')) return experimentSetup();
     return experimentSetup() + `<section class="rp-panel"><h2>הרצה במחשב שלך, תוצאות משותפות</h2><p>תחילה מתקינים ומגדירים את הסנכרון לפי <a href="/docs/TEAM_SETUP.md" target="_blank" rel="noopener">מדריך הצוות</a>. לאחר מכן מפעילים את הפקודה בתיקיית העותק שלך. אין צורך להשאיר פורטל מקומי פועל.</p><pre dir="ltr">python shared_runner.py --models 1 --metadata 1 --num-contracts 20</pre><p>כל תחזית נשמרת קודם במחשב שלך. תוצאות חדשות נשלחות לענן בזמן ההרצה, וכל חברי הצוות רואים אותן כאן. ניתוק אינו עוצר את הניסוי; אפשר לסנכרן שוב לאחר החיבור.</p><p>להדגמה ללא קריאות למודל: <code dir="ltr">python shared_runner.py --demo</code></p></section>`;
--- a/portal_assets/app.js
+++ b/portal_assets/app.js
@@ -39,3 +39,3 @@
 function detailView(r=state.detail){if(!r)return '<p>בחרו דוגמה כדי לראות את הקלט המתועד, ה־hint והפלט.</p>';return `<h2><bdi>${escape(r.contract_id)}</bdi></h2><p>מצב: ${escape(r.status)} · זמן הכרעה: ${num(r.inference_ms)} ms · hint ${r.hint_cached?'מה־cache':'מחושב'}</p>${r.error?`<p class="hl-warning">${escape(r.error_phase)}: ${escape(r.error)}</p>`:''}<h3>ה־hint</h3><pre dir="ltr">${escape(JSON.stringify(r.hints,null,2))}</pre>${r.hint_audit&&Object.keys(r.hint_audit).length?`<h3>EvidenceScout · תיעוד פנימי שלא נשלח למודל</h3><p>זרוע: <bdi>${escape(r.hint_audit.arm||'')}</bdi> · חילוץ: <bdi>${escape(r.hint_audit.extraction_method||'לא רלוונטי')}</bdi> · טוקנים ברמז: ${escape(r.hint_audit.formatted_metadata_tokens??'—')}</p><details><summary>מוקדים, ציונים פנימיים, הקשר לא פתור והשמטות תקציב</summary><pre dir="ltr">${escape(JSON.stringify(r.hint_audit,null,2))}</pre></details>`:''}<h3>פלט גולמי מהמסלול הקיים</h3><pre dir="ltr">${escape(r.raw_output||'לא זמין')}</pre><h3>מידע על הקלט והחיתוך</h3><pre dir="ltr">${escape(JSON.stringify(r.input_info||{},null,2))}</pre><details><summary>הקלט שנשלח / הוכן למודל</summary><pre dir="ltr">${escape(r.actual_input||r.source_preview||'לא תועד')}</pre></details><p class="rp-note">במודלי יצירה מקומיים נשמר הקלט אחרי חיתוך הטוקנים. במסלולי SDK/API נשמר הטקסט שהועבר לספרייה; חיתוך פנימי אצל הספק אינו נצפה.</p>`}
-function connection(){return experimentSetup()+`<section class="rp-panel"><h2>שני טרמינלים, מאגר מקומי אחד</h2><p>הפעילו את הפורטל בטרמינל אחד, והשאירו אותו פתוח:</p><pre dir="ltr">python portal.py --open</pre><p>בטרמינל נוסף הפעילו הרצה. שני התנאים משתמשים באותם קבצים:</p><pre dir="ltr">python experiment_runner.py --models 1 --metadata 1 --num-contracts 20</pre><p>סוגי hints: ‏1 SmartBERT, ‏2 השלמת זנב והפניות imports, ‏3 מבנה וזרימת ערך, ‏4 כרטיס ידע אבטחתי קבוע. אפשר לציין כמה מודלים או hints עם פסיקים.</p><p>מאגר נוכחי:</p><pre dir="ltr">${escape(databasePath)}</pre><p class="rp-note">אין כאן חיבור לענן. אין שימוש ב־API לצורך תצוגת הפורטל. הרצות המודלים ממשיכות להשתמש בספקים ובהרשאות שבפרויקט שלכם.</p></section>`}
+function connection(){if(setup.hints.includes('10'))return experimentSetup();return experimentSetup()+`<section class="rp-panel"><h2>שני טרמינלים, מאגר מקומי אחד</h2><p>הפעילו את הפורטל בטרמינל אחד, והשאירו אותו פתוח:</p><pre dir="ltr">python portal.py --open</pre><p>בטרמינל נוסף הפעילו הרצה. שני התנאים משתמשים באותם קבצים:</p><pre dir="ltr">python experiment_runner.py --models 1 --metadata 1 --num-contracts 20</pre><p>סוגי hints: ‏1 SmartBERT, ‏2 השלמת זנב והפניות imports, ‏3 מבנה וזרימת ערך, ‏4 כרטיס ידע אבטחתי קבוע. אפשר לציין כמה מודלים או hints עם פסיקים.</p><p>מאגר נוכחי:</p><pre dir="ltr">${escape(databasePath)}</pre><p class="rp-note">אין כאן חיבור לענן. אין שימוש ב־API לצורך תצוגת הפורטל. הרצות המודלים ממשיכות להשתמש בספקים ובהרשאות שבפרויקט שלכם.</p></section>`}
 function render(){const pages={newHints:['הרמזים החדשים','כרטיסים מצוירים, תוצאות ומגבלות'],home:['מפת המחקר','מהרמז הראשון להחלטה מבוססת'],allRuns:['כל הריצות','שמות, סינון והשפעת ה־hint בכל הניסויים'],overview:['תוצאות והשוואות','מדדים מתוצאות שנשמרו במחשב שלך'],graphs:['גרפים והשוואות','אותו ניסוי, אותם קבצים, עם ובלי hint'],runs:['יומן ניסויים','תצורות, היסטוריה וייצוא'],errors:['חקירת החלטות','מה השתנה, ומה נכשל'],library:['הספרייה','הגדרות ומטריצת המדדים מול המאמרים'],help:['איך להשתמש בפורטל','מדריך למסכים, למדדים ולהרצות'],export:['תדפיס לי','דשבורד נייד וייצוא ניסוי'],ingest:['ניסוי חדש','בחירת מודל וסוגי hint והכנת פקודת הרצה'],metricRecords:['פירוט מדדים','מהתוצאה המסכמת לרשומות ולפערים בין האמת לחיזוי']};const heading=pages[state.view];const analytical=['overview','graphs','runs','errors','metricRecords'].includes(state.view);root.innerHTML=`<div class="rp-demo">${data?.config.demo?'נתוני הדגמה סינתטיים · לא תוצאות מחקר':'HintLab מקומי · הנתונים נשמרים במחשב שלך'}<span>רענון כל 5 שניות</span></div><div class="rp-shell"><aside class="rp-sidebar"><div class="rp-brand"><span class="rp-brand-mark">H</span><div><strong>HintLab</strong><div class="rp-muted">מעבדת חוזים חכמים</div></div></div><nav class="rp-nav" aria-label="מסכי הפורטל">${Object.entries(pages).map(([key,v])=>`<button type="button" data-view="${key}" aria-pressed="${state.view===key}">${v[0]}</button>`).join('')}</nav><div class="rp-project"><strong>סביבת מחקר מקומית</strong><p>SQLite · Python</p><span class="rp-muted">${busy?'מעדכן…':'localhost בלבד'}</span></div></aside><main class="rp-main"><header class="rp-header"><div><h1>${heading[0]}</h1><p>${heading[1]}</p></div><button type="button" class="rp-button" data-refresh>רענן עכשיו</button></header>${notice?`<div class="hl-warning" role="alert">${escape(notice)}</div>`:''}${analytical&&experiments.length?filters():''}<div class="rp-view">${state.view==='newHints'?newHintsView():state.view==='allRuns'?allRunsView():state.view==='help'?helpView():state.view==='export'?exportView():state.view==='home'?home():state.view==='library'?library()+extraLibrary():state.view==='overview'?overview():state.view==='graphs'?charts():state.view==='runs'?runLog():state.view==='errors'?errorsView():state.view==='metricRecords'?metricRecords():connection()}</div></main></div>`;decorateUI();drawCharts();}
@@ -65,2 +65,3 @@
 hintChoices.push(['9','Audit Dictionary','רמז מותאם מממצאי ביקורת ציבוריים · Qwen מקומי']);
+hintChoices.push(['10','VPD9 · חסום מדעית','מילון שיעורים היסטוריים · בדיקת קלט טכנית בלבד']);
 const setup={hints:['1'],model:'1',count:'20',seed:'42',dataset:'all',evidenceArm:'evidence_scout_full'};
@@ -70,10 +71,11 @@
 function filteredExperiments(){return experiments.filter(e=>!state.hintFilter||hintKey(e.config)===state.hintFilter)}
-function hintFilterControl(){return `<label class="rp-filter"><span>תצורת hint בניסוי</span><select data-select="hintFilter"><option value="">כל התצורות</option>${['9','1','2','3','4','5','6','7','8','1,2','1,3','1,4','2,3','2,4','3,4','1,2,3','1,2,4','1,3,4','2,3,4','1,2,3,4'].map(key=>`<option value="${key}" ${state.hintFilter===key?'selected':''}>${escape(hintLabel(key))}</option>`).join('')}</select></label>`}
+function hintFilterControl(){return `<label class="rp-filter"><span>תצורת hint בניסוי</span><select data-select="hintFilter"><option value="">כל התצורות</option>${['10','9','1','2','3','4','5','6','7','8','1,2','1,3','1,4','2,3','2,4','3,4','1,2,3','1,2,4','1,3,4','2,3,4','1,2,3,4'].map(key=>`<option value="${key}" ${state.hintFilter===key?'selected':''}>${escape(hintLabel(key))}</option>`).join('')}</select></label>`}
 function changeBadge(before,after,lower=false,counts=false){if(before==null||after==null)return '<span class="hl-change neutral">אין זוג ערכים להשוואה</span>';const d=after-before;if(Math.abs(d)<1e-10)return `<span class="hl-change neutral">${icon('minus')} ללא שינוי</span>`;const good=lower?d<0:d>0;return `<span class="hl-change ${good?'improved':'worsened'}">${icon(d>0?'trending-up':'trending-down')}<bdi>${counts?Math.abs(d):Math.abs(100*d).toFixed(1)}</bdi> ${counts?'קבצים':'נ״א'} · ${good?'שיפור':'הרעה'}</span>`}
 function pairedPanel(){if(!data?.pairs.length)return '';let p=data.pairs.find(p=>String(p.model_id)===state.compareModel)||data.pairs[0];state.compareModel=String(p.model_id);const a=p.before,b=p.after;const beforeRun=data.runs.find(r=>r.id===p.before_run),afterRun=data.runs.find(r=>r.id===p.after_run),complete=beforeRun?.status==='completed'&&afterRun?.status==='completed';return `<section class="hl-paired" aria-label="השוואת עם ובלי hint על אותם קבצים"><div class="hl-paired-heading"><div><span class="rp-eyebrow">HINT IMPACT</span><h2>מה השתנה בעקבות ה־hint?</h2><p>${escape(hintLabel(hintKey(data.config)))}</p></div><label class="rp-filter"><span>מודל להשוואה</span><select data-select="compareModel">${data.pairs.map(q=>`<option value="${q.model_id}" ${q===p?'selected':''}>${escape(q.model_name)}</option>`).join('')}</select></label></div><div class="hl-pair-scope"><strong>${p.paired} קבצים משותפים עם שתי הכרעות תקפות</strong><span>${p.excluded} קבצים מהתוצאות אינם בזיווג · ${complete?'שני התנאים הסתיימו':'השוואה זמנית — הריצה טרם הושלמה'}</span></div>${!p.paired?'<p class="hl-warning">עדיין אין זוגות תקפים להשוואה. המדדים יופיעו לאחר שיש תוצאה בשני התנאים לאותו קובץ.</p>':`<div class="hl-impact-grid">${comparisonMetricSpecs().map(([k,name,help,lower])=>`<article class="hl-impact-card" data-impact="${k}"><h3><button type="button" class="hl-metric-link" data-inspect-metric="${k}" aria-label="${name} · הצג רשומות"><bdi>${name}</bdi></button></h3><p>${help}</p><div class="hl-before-after"><div><span>בלי hint</span><strong>${formatMetric(k,a[k])}</strong></div><span class="hl-flow" aria-hidden="true">←</span><div><span>עם hint</span><strong>${formatMetric(k,b[k])}</strong></div></div>${metricChange(k,a[k],b[k],lower)}<span class="hl-open-records">הצג רשומות</span></article>`).join('')}</div><div class="hl-section-title"><h3>מטריצת בלבול · לפני ואחרי</h3><span>כל תא מציג את שני התנאים ואת השינוי</span></div><div class="hl-matrix hl-matrix-compare">${[['tp','TP','פגיע שזוהה',false],['fn','FN','פגיע שהוחמץ',true],['fp','FP','התרעת שווא',true],['tn','TN','תקין שזוהה',false]].map(([k,name,help,lower])=>`<article data-cell="${k}"><h3><button type="button" class="hl-metric-link" data-inspect-metric="${k}" aria-label="${name} · הצג רשומות"><bdi>${name}</bdi> · ${help}</button></h3><div class="hl-before-after"><div><span>בלי hint</span><strong>${a[k]}</strong></div><span class="hl-flow" aria-hidden="true">←</span><div><span>עם hint</span><strong>${b[k]}</strong></div></div>${changeBadge(a[k],b[k],lower,true)}</article>`).join('')}</div><div class="hl-section-title"><h3>מאחורי השינוי במספרים</h3><span>לחצו כדי לראות את הקבצים</span></div><div class="hl-transition-grid">${[['repair','תוקנו',p.repairs,'משגוי לנכון','improved'],['harm','התקלקלו',p.harms,'מנכון לשגוי','worsened'],['same_correct','נשארו נכונים',p.examples.filter(x=>x.kind==='same_correct').length,'ללא שינוי בנכונות','neutral'],['same_wrong','נשארו שגויים',p.examples.filter(x=>x.kind==='same_wrong').length,'ללא שינוי בנכונות','neutral']].map(([kind,name,count,help,tone])=>`<button type="button" class="hl-transition ${tone}" data-transition="${kind}" data-pair-model="${p.model_id}"><span>${name}</span><strong>${count}</strong><small>${help}</small></button>`).join('')}</div><details class="hl-more-metrics"><summary>יתר המדדים וזמן המסלול · אותם זוגות בלבד</summary>${table(['מדד','בלי hint','עם hint','שינוי'],[['accuracy','Accuracy',false],['specificity','Specificity',false],['fnr','FNR',true],['f2','F2',false],['balanced_accuracy','Balanced Accuracy',false],['mcc','MCC',false]].map(([k,name,lower])=>`<tr>${cell(name)}${cell(k==='mcc'?num(a[k]):pct(a[k]))}${cell(k==='mcc'?num(b[k]):pct(b[k]))}${cell(k==='mcc'?(a[k]==null||b[k]==null?'—':`<bdi>${b[k]-a[k]>=0?'+':''}${num(b[k]-a[k])}</bdi> יחידות MCC`):changeBadge(a[k],b[k],lower))}</tr>`))}<p>זמן pipeline ממוצע לקובץ: <bdi>${a.latency_mean_ms==null?'—':num(a.latency_mean_ms/1000)}</bdi> שנ׳ בלי hint · <bdi>${b.latency_mean_ms==null?'—':num(b.latency_mean_ms/1000)}</bdi> שנ׳ עם hint.</p><p class="rp-note">הזמן כולל את זמן יצירת ה־hint המקורי גם בשימוש ב־cache. אין כאן ציון כולל שמסתיר פשרה בין איכות לזמן.</p></details>`}<p class="rp-note">החצים מתארים שינוי מדוד במדגם; ירוק אינו הוכחת מובהקות. שיפור במדד אחד יכול לבוא לצד הרעה באחר. תיקון או קלקול מתארים מעבר בהכרעה, ולא מוכיחים את סיבת המעבר.</p></section>`}
-function buildCommand(){const base=projectRoot;if(!setup.hints.length)return '';if(setup.hints.includes('9'))return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv-models/bin/python scripts/run_audit_dictionary.py --model 2 --dataset ${setup.dataset==='all'?'dev250':setup.dataset} --num-contracts ${setup.count} --seed ${setup.seed}`;if(compactHintEngines[setup.hints[0]])return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python scripts/run_research_hint.py --engine ${compactHintEngines[setup.hints[0]]} --model ${setup.model} --dataset ${setup.dataset} --num-contracts ${setup.count} --seed ${setup.seed}`;if(setup.hints.includes('5'))return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python scripts/run_evidence_ablation.py --dataset ${setup.dataset} --arm ${setup.evidenceArm} --num-contracts ${setup.count} --seed ${setup.seed}`;return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python experiment_runner.py --models ${setup.model} --metadata ${[...setup.hints].sort().join(',')} --num-contracts ${setup.count} --seed ${setup.seed}${datasetChoices[setup.dataset].args}`}
-function experimentSetup(){return `<section class="rp-panel hl-setup"><span class="rp-eyebrow">NEW EXPERIMENT</span><h2>בחרו איזה hint לבדוק</h2><p>בחרו סוג אחד או שילוב. הניסוי יריץ את אותם קבצים ללא hint ואז עם התוספות שבחרתם.</p>${setup.hints.includes('9')?'<p class="rp-note">Audit Dictionary: מקורות ציבוריים שהורדו מראש, בחירה לפי תחביר הקוד ואפשרות ללא רמז. ההרצה מקומית על Qwen Coder 3B וכוללת בקרה אקראית. <a href="/audit-dictionary.html" target="_blank" rel="noopener">הסבר ותוצאות הפיילוט</a></p>':''}<fieldset class="hl-hint-choices"><legend>סוגי hint</legend>${hintChoices.filter(h=>h[0]!=='5').map(([id,name,help])=>`<label class="hl-hint-choice"><input type="checkbox" data-setup-hint="${id}" ${setup.hints.includes(id)?'checked':''}><span><strong>${id} · ${name}</strong><small>${help}</small></span></label>`).join('')}</fieldset>${setup.hints.includes('5')?`<p class="rp-note">EvidenceScout זמין כרגע במסלול Qwen Coder 3B בלבד. הוא מריץ baseline טרי לצד הזרוע שנבחרה; ״כל הזרועות״ כולל שש תצורות וחולק baseline אחד.</p><label class="rp-filter"><span>זרוע EvidenceScout</span><select data-setup="evidenceArm">${[['evidence_scout_full','הרמז המלא'],['ast_only','ראיות AST בלבד'],['ast_plus_semantic','AST ובחירה סמנטית, ללא שאלה'],['length_control','ביקורת אורך ומיקום'],['hint1','Hint1 הקיים להשוואה'],['all','כל שש זרועות הניסוי']].map(([id,name])=>`<option value="${id}" ${setup.evidenceArm===id?'selected':''}>${name}</option>`).join('')}</select></label>`:''}${compactHintEngines[setup.hints[0]]?'<p class="rp-note">מסלול ניסויי: הרמז נבנה מהקוד בלבד, ונבדק מול baseline טרי על אותם חוזים. נתמכים JEV וארבעת מודלי היצירה המופיעים בבורר. חוזה שאינו נכנס לחלון הקלט המלא לא יקבל הכרעה באמצעות חיתוך שקט.</p>':''}<div class="rp-filters"><label class="rp-filter"><span>דאטה סט להרצה</span><select data-setup="dataset">${Object.entries(datasetChoices).filter(([id])=>!setup.hints.includes('9')||id!=='all').map(([id,d])=>`<option value="${id}" ${setup.dataset===id?'selected':''}>${d.name}</option>`).join('')}</select></label><label class="rp-filter"><span>מודל</span><select data-setup="model" ${setup.hints.includes('5')||setup.hints.includes('9')?'disabled':''}>${[['1','JEV'],['2','Qwen2.5-Coder-3B'],['3','Clef-flash'],['4','GLiNER2.5-Decide'],['5','Llama 3.1-8B'],['6','Mistral-7B'],['7','Qwen2.5-7B'],['8','Phi-3.5-mini'],['9','Gemma 2-9B'],['10','DeBERTa-v3-base']].filter(([id])=>!compactHintEngines[setup.hints[0]]||['1','2','6','7','8'].includes(id)).map(([id,name])=>`<option value="${id}" ${setup.model===id?'selected':''}>${name}</option>`).join('')}</select></label><label class="rp-filter"><span>מספר קבצים · עד גודל המאגר</span><input type="number" min="1" max="${datasetChoices[setup.dataset].max}" step="1" value="${setup.count}" data-setup="count"></label><label class="rp-filter"><span>seed לדגימת הקבצים</span><input type="number" min="0" max="2147483647" step="1" value="${setup.seed}" data-setup="seed"></label></div><p class="rp-note">הדאטה סט קובע מאיזה מאגר דוגמים; מספר הקבצים קובע כמה חוזים ירוצו ממנו. כדי להריץ את כל המדגם של בן, בחרו בו והזינו 500. מדגם בן כולל קוד ללא הערות ומשמש לפיתוח, ולא לבדיקה עיוורת. לפני שימוש ראשון בו במחשב אחר, עדכנו את עותק הפרויקט לפי <a href="/docs/TEAM_SETUP.md#dataset-selection" target="_blank" rel="noopener">מדריך הצוות</a>.</p><p class="rp-note">בכל הפעלה נוצר ניסוי חדש. אותה גרסת CSV, אותו seed ואותו גודל מדגם יוצרים את אותו מדגם בפיילוט. המטרה היא לבודד תרומות: 1 בלבד בודק את הקלסיפייר; 2 ו־3 מוסיפים הקשר מסוגים אחרים.</p><div id="setup-command-region">${commandPreview()}</div></section>`}
-function commandPreview(){const command=buildCommand();return `${command?`<h3>הפקודה לטרמינל של ההרצה</h3><pre dir="ltr" id="setup-command">${escape(command)}</pre><button type="button" class="rp-button rp-button-primary" data-copy-command>העתק פקודת הרצה</button>`:'<p class="hl-warning">בחרו לפחות סוג hint אחד. התנאי ללא hint נכלל אוטומטית בכל ניסוי.</p>'}<p id="setup-status" role="status"></p><p class="rp-note">הבחירה כאן מכינה פקודה בלבד. מדביקים אותה בלשונית הטרמינל הנוספת; הקריאות למודלים מתחילות רק כשמריצים אותה. הפורטל הפעיל יקבל את התוצאות אוטומטית.</p>`}
+function buildCommand(){const base=projectRoot;if(setup.hints.includes('10'))return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv-models/bin/python scripts/run_vpd9.py --mode preflight --allow-pilot-technical --dictionary knowledge/vpd9/pilot/vulnerability_priors.json --num-contracts ${setup.count}`;if(!setup.hints.length)return '';if(setup.hints.includes('9'))return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv-models/bin/python scripts/run_audit_dictionary.py --model 2 --dataset ${setup.dataset==='all'?'dev250':setup.dataset} --num-contracts ${setup.count} --seed ${setup.seed}`;if(compactHintEngines[setup.hints[0]])return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python scripts/run_research_hint.py --engine ${compactHintEngines[setup.hints[0]]} --model ${setup.model} --dataset ${setup.dataset} --num-contracts ${setup.count} --seed ${setup.seed}`;if(setup.hints.includes('5'))return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python scripts/run_evidence_ablation.py --dataset ${setup.dataset} --arm ${setup.evidenceArm} --num-contracts ${setup.count} --seed ${setup.seed}`;return `cd '${base.replace(/'/g,"'\"'\"'")}'\n.venv/bin/python experiment_runner.py --models ${setup.model} --metadata ${[...setup.hints].sort().join(',')} --num-contracts ${setup.count} --seed ${setup.seed}${datasetChoices[setup.dataset].args}`}
+function vpdSetup(){return `<section class="rp-panel hl-setup"><h2>10 · VPD9</h2><p><strong>חסום לניסוי מדעי · פיילוט טכני בלבד</strong></p><p>מילון קבוע של שיעורי תיוג והתראות היסטוריים. אלה אינם הסתברות לחולשה בחוזה. המקורות נשמרים בנפרד.</p><p><a href="/vpd9.html" target="_blank" rel="noopener">מקורות, תנאי הסף והתקדמות</a></p><fieldset class="hl-hint-choices"><legend>סוגי hint</legend>${hintChoices.filter(h=>h[0]!=='5').map(([id,name,help])=>`<label class="hl-hint-choice"><input type="checkbox" data-setup-hint="${id}" ${id==='10'?'checked':''}><span><strong>${id} · ${name}</strong><small>${help}</small></span></label>`).join('')}</fieldset><p>הפקודה בודקת קלטים מלאים עם הטוקנייזר המקומי של Qwen. אין טעינת מודל, חיזוי או סנכרון. המדגם הקיים הוא לפיתוח בלבד.</p><label class="rp-filter"><span>מספר קטעי פיתוח לבדיקת קלט</span><input type="number" min="1" max="250" value="${setup.count}" data-setup="count"></label><div id="setup-command-region">${commandPreview()}</div></section>`}
+function experimentSetup(){if(setup.hints.includes('10'))return vpdSetup();return `<section class="rp-panel hl-setup"><span class="rp-eyebrow">NEW EXPERIMENT</span><h2>בחרו איזה hint לבדוק</h2><p>בחרו סוג אחד או שילוב. הניסוי יריץ את אותם קבצים ללא hint ואז עם התוספות שבחרתם.</p>${setup.hints.includes('9')?'<p class="rp-note">Audit Dictionary: מקורות ציבוריים שהורדו מראש, בחירה לפי תחביר הקוד ואפשרות ללא רמז. ההרצה מקומית על Qwen Coder 3B וכוללת בקרה אקראית. <a href="/audit-dictionary.html" target="_blank" rel="noopener">הסבר ותוצאות הפיילוט</a></p>':''}<fieldset class="hl-hint-choices"><legend>סוגי hint</legend>${hintChoices.filter(h=>h[0]!=='5').map(([id,name,help])=>`<label class="hl-hint-choice"><input type="checkbox" data-setup-hint="${id}" ${setup.hints.includes(id)?'checked':''}><span><strong>${id} · ${name}</strong><small>${help}</small></span></label>`).join('')}</fieldset>${setup.hints.includes('5')?`<p class="rp-note">EvidenceScout זמין כרגע במסלול Qwen Coder 3B בלבד. הוא מריץ baseline טרי לצד הזרוע שנבחרה; ״כל הזרועות״ כולל שש תצורות וחולק baseline אחד.</p><label class="rp-filter"><span>זרוע EvidenceScout</span><select data-setup="evidenceArm">${[['evidence_scout_full','הרמז המלא'],['ast_only','ראיות AST בלבד'],['ast_plus_semantic','AST ובחירה סמנטית, ללא שאלה'],['length_control','ביקורת אורך ומיקום'],['hint1','Hint1 הקיים להשוואה'],['all','כל שש זרועות הניסוי']].map(([id,name])=>`<option value="${id}" ${setup.evidenceArm===id?'selected':''}>${name}</option>`).join('')}</select></label>`:''}${compactHintEngines[setup.hints[0]]?'<p class="rp-note">מסלול ניסויי: הרמז נבנה מהקוד בלבד, ונבדק מול baseline טרי על אותם חוזים. נתמכים JEV וארבעת מודלי היצירה המופיעים בבורר. חוזה שאינו נכנס לחלון הקלט המלא לא יקבל הכרעה באמצעות חיתוך שקט.</p>':''}<div class="rp-filters"><label class="rp-filter"><span>דאטה סט להרצה</span><select data-setup="dataset">${Object.entries(datasetChoices).filter(([id])=>!setup.hints.includes('9')||id!=='all').map(([id,d])=>`<option value="${id}" ${setup.dataset===id?'selected':''}>${d.name}</option>`).join('')}</select></label><label class="rp-filter"><span>מודל</span><select data-setup="model" ${setup.hints.includes('5')||setup.hints.includes('9')?'disabled':''}>${[['1','JEV'],['2','Qwen2.5-Coder-3B'],['3','Clef-flash'],['4','GLiNER2.5-Decide'],['5','Llama 3.1-8B'],['6','Mistral-7B'],['7','Qwen2.5-7B'],['8','Phi-3.5-mini'],['9','Gemma 2-9B'],['10','DeBERTa-v3-base']].filter(([id])=>!compactHintEngines[setup.hints[0]]||['1','2','6','7','8'].includes(id)).map(([id,name])=>`<option value="${id}" ${setup.model===id?'selected':''}>${name}</option>`).join('')}</select></label><label class="rp-filter"><span>מספר קבצים · עד גודל המאגר</span><input type="number" min="1" max="${datasetChoices[setup.dataset].max}" step="1" value="${setup.count}" data-setup="count"></label><label class="rp-filter"><span>seed לדגימת הקבצים</span><input type="number" min="0" max="2147483647" step="1" value="${setup.seed}" data-setup="seed"></label></div><p class="rp-note">הדאטה סט קובע מאיזה מאגר דוגמים; מספר הקבצים קובע כמה חוזים ירוצו ממנו. כדי להריץ את כל המדגם של בן, בחרו בו והזינו 500. מדגם בן כולל קוד ללא הערות ומשמש לפיתוח, ולא לבדיקה עיוורת. לפני שימוש ראשון בו במחשב אחר, עדכנו את עותק הפרויקט לפי <a href="/docs/TEAM_SETUP.md#dataset-selection" target="_blank" rel="noopener">מדריך הצוות</a>.</p><p class="rp-note">בכל הפעלה נוצר ניסוי חדש. אותה גרסת CSV, אותו seed ואותו גודל מדגם יוצרים את אותו מדגם בפיילוט. המטרה היא לבודד תרומות: 1 בלבד בודק את הקלסיפייר; 2 ו־3 מוסיפים הקשר מסוגים אחרים.</p><div id="setup-command-region">${commandPreview()}</div></section>`}
+function commandPreview(){const command=buildCommand();if(setup.hints.includes('10'))return `<h3>בדיקת קלט טכנית</h3><pre dir="ltr" id="setup-command">${escape(command)}</pre><button type="button" class="rp-button" data-copy-command>העתק פקודת בדיקה</button><p id="setup-status" role="status"></p><p class="rp-note">תיקיית פלט חדשה נוצרת מקומית. אין קריאות למודל או סנכרון לפורטל.</p>`;return `${command?`<h3>הפקודה לטרמינל של ההרצה</h3><pre dir="ltr" id="setup-command">${escape(command)}</pre><button type="button" class="rp-button rp-button-primary" data-copy-command>העתק פקודת הרצה</button>`:'<p class="hl-warning">בחרו לפחות סוג hint אחד. התנאי ללא hint נכלל אוטומטית בכל ניסוי.</p>'}<p id="setup-status" role="status"></p><p class="rp-note">הבחירה כאן מכינה פקודה בלבד. מדביקים אותה בלשונית הטרמינל הנוספת; הקריאות למודלים מתחילות רק כשמריצים אותה. הפורטל הפעיל יקבל את התוצאות אוטומטית.</p>`}
 function updateSetupPreview(){const region=root.querySelector('#setup-command-region'),pre=root.querySelector('#setup-command'),command=buildCommand();if(pre&&command){pre.textContent=command;const status=root.querySelector('#setup-status');if(status)status.textContent=''}else if(region)region.innerHTML=commandPreview()}
-root.addEventListener('change',e=>{const t=e.target;if(t.dataset.setupHint){if(t.dataset.setupHint==='9'){setup.hints=t.checked?['9']:[];if(t.checked){setup.model='2';setup.dataset='dev250';setup.count='30'}render();return}setup.hints=setup.hints.filter(h=>h!=='9');if(['5','6','7','8'].includes(t.dataset.setupHint)){setup.hints=t.checked?[t.dataset.setupHint]:[];if(t.checked&&(t.dataset.setupHint==='5'||!['1','2','6','7','8'].includes(setup.model)))setup.model='2'}else{setup.hints=t.checked?[...new Set([...setup.hints.filter(h=>!['5','6','7','8'].includes(h)),t.dataset.setupHint])]:setup.hints.filter(h=>h!==t.dataset.setupHint)}render()}else if(t.dataset.setup){if(t.dataset.setup==='dataset'){selectSetupDataset(t.value);render();return}if(['model','evidenceArm'].includes(t.dataset.setup))setup[t.dataset.setup]=t.value;else{if(!t.checkValidity()){t.reportValidity();t.value=setup[t.dataset.setup];return}setup[t.dataset.setup]=t.value}updateSetupPreview()}});
+root.addEventListener('change',e=>{const t=e.target;if(t.dataset.setupHint){if(t.dataset.setupHint==='10'){setup.hints=t.checked?['10']:[];if(t.checked){setup.model='2';setup.dataset='dev250';setup.count='2'}render();return}setup.hints=setup.hints.filter(h=>h!=='10');if(t.dataset.setupHint==='9'){setup.hints=t.checked?['9']:[];if(t.checked){setup.model='2';setup.dataset='dev250';setup.count='30'}render();return}setup.hints=setup.hints.filter(h=>h!=='9');if(['5','6','7','8'].includes(t.dataset.setupHint)){setup.hints=t.checked?[t.dataset.setupHint]:[];if(t.checked&&(t.dataset.setupHint==='5'||!['1','2','6','7','8'].includes(setup.model)))setup.model='2'}else{setup.hints=t.checked?[...new Set([...setup.hints.filter(h=>!['5','6','7','8'].includes(h)),t.dataset.setupHint])]:setup.hints.filter(h=>h!==t.dataset.setupHint)}render()}else if(t.dataset.setup){if(t.dataset.setup==='dataset'){selectSetupDataset(t.value);render();return}if(['model','evidenceArm'].includes(t.dataset.setup))setup[t.dataset.setup]=t.value;else{if(!t.checkValidity()){t.reportValidity();t.value=setup[t.dataset.setup];return}setup[t.dataset.setup]=t.value}updateSetupPreview()}});
 root.addEventListener('click',async e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.transition){state.errorModel=b.dataset.pairModel;state.errorFilter=b.dataset.transition;state.detail=null;state.view='errors';render();root.querySelector('h1').scrollIntoView({block:'start'})}else if(b.hasAttribute('data-copy-command')){const status=root.querySelector('#setup-status');try{await navigator.clipboard.writeText(buildCommand());const liveStatus=root.querySelector('#setup-status');if(!liveStatus)return;liveStatus.textContent='הפקודה הועתקה. הדביקו אותה בטרמינל של ההרצה ולחצו Enter.'}catch(_){const range=document.createRange();range.selectNodeContents(root.querySelector('#setup-command'));const selection=window.getSelection();selection.removeAllRanges();selection.addRange(range);status.textContent='הפקודה מסומנת. לחצו ⌘+C כדי להעתיק.'}}});
```

## נספח ה — קוד מלא של הקבצים החדשים

### vpd9/__init__.py

SHA256: `e6935cec2ae3fbc18709e517612cc2d8a1e8a15574bbfa3d7ef593cfab151e6e`

````python
"""VPD9 research track (portal ID 10). Independent of historical hint 9."""

VERSION = 'vpd9-0.3.0'
PORTAL_ID = 10

````

### vpd9/core.py

SHA256: `258f717c9dec9700e05263a29ed17352d40456e8c0b03a34a4d4489e666ae0d4`

````python
"""Fail-closed dictionary loading and source-specific experimental controls.

Inputs to generation contain source code and frozen configuration only. Aggregate
artifacts can only enter the explicitly named mock/preflight path.
"""
from dataclasses import dataclass
import hashlib
import json
import random
from pathlib import Path

from . import VERSION

PILOT_SHA256 = '39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf'
GATES = ('source_lineage', 'mainnet_source_linkage', 'issue_identity',
         'tool_success_coverage', 'evaluation_project_family_exclusion', 'holdout_reserved')
CONDITIONS = ('baseline', 'neutral', 'categories', 'rates', 'permuted')


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


@dataclass(frozen=True)
class FrozenConfig:
    dictionary_path: str
    dictionary_sha256: str
    source: str
    condition: str = 'rates'
    seed: int = 20261205
    max_hint_tokens: int = 650
    selected_categories: tuple = ()

    def __post_init__(self):
        if type(self.selected_categories) is not tuple or any(type(k) is not str for k in self.selected_categories):
            raise ValueError('Frozen categories must be a tuple of strings')
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError('Invalid frozen permutation seed')


def load_verified(config):
    """Changing a status string is insufficient: every gate and artifact is checked.

    The expected dictionary digest must be frozen outside the artifact. This is
    integrity checking, not cryptographic attestation of scientific judgments.
    """
    p = Path(config.dictionary_path)
    raw = p.read_bytes()
    if sha(raw) != config.dictionary_sha256:
        raise ValueError('Dictionary SHA256 mismatch')
    data = json.loads(raw)
    if data.get('schema') != 'vpd9-row-level-v1' or data.get('status') != 'verified_eth_corpus':
        raise ValueError('Scientific gate closed: verified row-level corpus required')
    if data.get('aggregate_pilot') is not False:
        raise ValueError('Aggregate pilot cannot be promoted')
    if any(data.get('gates', {}).get(k) is not True for k in GATES):
        raise ValueError('Scientific gate closed: provenance/overlap/holdout/coverage missing')
    artifacts = data.get('artifacts', {})
    if not artifacts:
        raise ValueError('Missing row-level artifacts')
    for name, digest in artifacts.items():
        f = (p.parent / name).resolve()
        if not f.is_relative_to(p.parent.resolve()) or sha(f.read_bytes()) != digest:
            raise ValueError('Row-level artifact SHA256 mismatch')
    return data


def load_pilot(path):
    """Technical mock/preflight only; never called by load_verified."""
    p = Path(path)
    import csv
    import io
    raw = (p.parent / 'published_counts.csv').read_bytes()
    if sha(raw) != PILOT_SHA256:
        raise ValueError('Pilot CSV SHA256 mismatch')
    data = json.loads(p.read_text())
    if data.get('status') != 'pilot_only_overlap_unverified' or data.get('version') != '0.2-reviewed-aggregate':
        raise ValueError('Pilot integrity/status mismatch')
    expected = {}
    for row in csv.DictReader(io.StringIO(raw.decode())):
        n, d = int(row['count']), int(row['denominator'])
        expected.setdefault(row['source'], {})[row['category']] = {
            'count': n, 'denominator': d, 'rate': n/d, 'unit': row['unit'],
            'metric_kind': 'reported_finding_share' if row['source'] == 'dappscan_readme' else 'historical_tool_alert_rate'}
    if data.get('metrics') != expected or data.get('input_sha256') != PILOT_SHA256:
        raise ValueError('Pilot dictionary integrity mismatch')
    return data


def render(source, data, config, count_tokens):
    if not isinstance(source, str) or not source.strip():
        raise ValueError('Missing source')
    if config.condition not in CONDITIONS:
        raise ValueError('Unknown condition')
    if type(config.max_hint_tokens) is not int or not 0 < config.max_hint_tokens <= 650:
        raise ValueError('Invalid hint budget')
    if not callable(count_tokens):
        raise ValueError('Tokenizer counter required')
    rows = data['metrics'][config.source]
    keys = sorted(config.selected_categories or rows)
    if len(set(keys)) != len(keys) or any(k not in rows for k in keys):
        raise ValueError('Invalid frozen category selection')
    values = [rows[k] for k in keys]
    if config.condition == 'permuted':
        # Shuffle complete records; count, denominator, unit and rate stay together.
        random.Random(config.seed).shuffle(values)
    audit = {'version': VERSION, 'source': config.source, 'condition': config.condition,
             'dictionary_sha256': config.dictionary_sha256, 'seed': config.seed,
             'status': data['status'], 'labels_accessed': False, 'selected_categories': keys,
             'control_caveat': 'Controls are active; neutrality and threshold-only effects are unproven.'}
    if config.condition == 'baseline':
        return {'metadata': {}, 'audit': {**audit, 'hint_tokens': 0}}
    kind = rows[keys[0]]['metric_kind']
    prefix = ('Historical context: ' + kind + '. NOT validated vulnerability prevalence. '
              'Not a score for this contract; missing reports are unknown.\n')
    lines = [prefix]
    for key, row in zip(keys, values):
        lines.append(key if config.condition == 'categories' else
                     f'{key}: {row["count"]}/{row["denominator"]} ({row["rate"]:.2%})')
    lines.append('Decide from code evidence. Rarity is not safety; categories may overlap.')
    text = '\n'.join(lines)
    def count(t):
        n = count_tokens(json.dumps({'vpd9': t}, indent=2))
        if type(n) is not int or n < 0:
            raise ValueError('Invalid token count')
        return n
    target = count(text)
    if config.condition == 'neutral':
        # Same wrapper/target as rates. No security categories/numbers added.
        text = 'Supplementary general reading context. '
        segment = 'Consider the supplied source in its entirety. '
        while count(text + segment) <= target:
            text += segment
        audit.update(target_tokens=target, residual_tokens=count(text)-target)
    n = count(text)
    if type(n) is not int or n < 0 or n > config.max_hint_tokens:
        raise ValueError(f'Hint token budget exceeded: {n}; no truncation allowed')
    audit.update(hint_tokens=n, text_sha256=sha(text.encode()))
    return {'metadata': {'vpd9': text}, 'audit': audit}


def generate(source, config, count_tokens):
    return render(source, load_verified(config), config, count_tokens)

````

### vpd9/corpus.py

SHA256: `cadffebf98faed26f55d81b6821409ae0d73dddfb446197342bf73cbae7508ca`

````python
"""Lossless row-level ingestion; unknowns never become clean observations.

No Solidity compilation or execution. All corpus files are local research data.
The current upstream exports cannot establish all mandatory scientific gates.
"""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile

from .core import GATES, canonical, sha

TOKEN = re.compile(r'''(?P<string>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<comment>//[^\r\n]*|/\*[\s\S]*?\*/)|(?P<space>\s+)|(?P<token>[A-Za-z_$][\w$]*|(?:0[xX][0-9a-fA-F]+|\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|>>=|<<=|\*\*|==|!=|<=|>=|&&|\|\||\+\+|--|=>|<<|>>|[{}()\[\];,.?:~+*/%<>=!&|^\-])''')


def lexical_hash(source):
    """Token-identity screening only. String content and token boundaries retained.

    Malformed/unsupported input is unknown. This is not an AST family proof.
    """
    tokens, pos = [], 0
    while pos < len(source):
        if source.startswith('/*', pos) and source.find('*/', pos+2) < 0:
            return None
        m = TOKEN.match(source, pos)
        if not m:
            return None
        if m.lastgroup in ('string', 'token'):
            tokens.append((m.lastgroup, m.group()))
        pos = m.end()
    return sha(canonical(tokens).encode())


def git_blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def checked_file(root, path, entries):
    file = root / path
    data = file.read_bytes()
    expected = entries.get(path)
    if not expected or git_blob(data) != expected:
        raise ValueError('Upstream Git blob mismatch: '+path)
    return data


def write_csv(path, fields, rows):
    with Path(path).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, '') for k in fields})


def audit_assignments(findings):
    """Requires independently established issue IDs, never source-position aliases."""
    issues, assignments = set(), set()
    for row in findings:
        if not row.get('finding_id'):
            raise ValueError('Unique audit issue identity unavailable')
        issue = (row['project'], row['finding_id'])
        issues.add(issue)
        for tag in row['categories']:
            assignments.add((*issue, tag))
    counts = collections.Counter(x[2] for x in assignments)
    return {'unique_findings': len(issues), 'label_assignments': len(assignments),
            'multi_label_findings': sum(sum(a[:2] == i for a in assignments) > 1 for i in issues),
            'counts': dict(counts), 'denominator': len(assignments)}


def tool_rate(runs, category):
    if len({(r['tool'], r['tool_version']) for r in runs}) > 1:
        raise ValueError('Compute each tool/version denominator separately')
    eligible = [r for r in runs if r['status'] == 'success' and category in r['supported_categories']]
    keys = [(r['contract_id'], r['tool'], r['tool_version']) for r in eligible]
    if len(set(keys)) != len(keys):
        raise ValueError('Duplicate tool run')
    n = sum(category in r['alerts'] for r in eligible)
    return {'count': n, 'denominator': len(eligible), 'rate': n/len(eligible) if eligible else None,
            'unknown_or_unsupported': len(runs)-len(eligible)}


def build(sources, evaluation_root, output):
    sources, evaluation_root, output = map(Path, (sources, evaluation_root, output))
    output.mkdir(parents=True, exist_ok=False)
    manifests, trees = {}, {}
    for name in ('DAppSCAN', 'smartbugs-wild', 'smartbugs-results'):
        root = sources / name
        manifests[name] = json.loads((root/'repository.json').read_text())
        tree = json.loads((root/'tree.json').read_text())
        trees[name] = {x['path']: x['sha'] for x in tree['tree'] if x['type'] == 'blob'}
        manifests[name]['root_tree_truncated'] = tree.get('truncated')
    # DAppSCAN root tree is truncated. Its complete SWC subtree has its own ID.
    dr = sources/'DAppSCAN'
    swctree = json.loads((dr/'SWCsource-tree.json').read_text())
    if swctree.get('truncated'):
        raise ValueError('Incomplete finding metadata inventory')
    for x in swctree['tree']:
        if x['type'] == 'blob':
            trees['DAppSCAN']['DAppSCAN-source/SWCsource/'+x['path']] = x['sha']

    # Use source text only for evaluation screening. No target label is read.
    eval_raw, eval_lex = set(), set()
    evaluation_inputs = []
    for directory in ('datasets/ben500/contracts', 'only contracts'):
        files = sorted((evaluation_root/directory).glob('*.sol'))
        for file in files:
            raw = file.read_bytes()
            eval_raw.add(sha(raw))
            h = lexical_hash(raw.decode('utf-8-sig', errors='replace'))
            if h:
                eval_lex.add(h)
        evaluation_inputs.append({'directory': directory, 'files': len(files)})
    if not evaluation_inputs[0]['files']:
        raise ValueError('Ben500 evaluation source inventory missing')

    refs, finding_rows = [], []
    dapp_counts = collections.Counter()
    for entry in swctree['tree']:
        if entry['type'] != 'blob':
            continue
        path = 'DAppSCAN-source/SWCsource/'+entry['path']
        raw = checked_file(dr, path, trees['DAppSCAN'])
        obj = json.loads(raw)
        if set(obj) != {'filePath', 'SWCs'}:
            raise ValueError('DAppSCAN schema drift: '+path)
        src = obj['filePath']
        f = dr/src
        if not f.resolve().is_relative_to(dr.resolve()):
            raise ValueError('Unsafe source path')
        if not f.is_file():
            raise ValueError('Linked source missing: '+src)
        code = f.read_bytes()
        source_hash = sha(code) if code is not None else ''
        lex = lexical_hash(code.decode('utf-8-sig', errors='replace')) if code else None
        project = entry['path'].split('/')[0]
        contract_id = 'dappscan:'+sha(src.encode())
        refs.append({'contract_id': contract_id, 'source': 'DAppSCAN', 'revision': manifests['DAppSCAN']['commit'],
            'project': project, 'source_path': src, 'raw_sha256': source_hash,
            'lexical_sha256': lex or '', 'chain_id': '', 'chain_evidence': 'unknown',
            'strict_eligible': False, 'exclusion_reason': 'source_to_mainnet_deployment_unverified',
            'evaluation_raw_match': source_hash in eval_raw, 'evaluation_lexical_match': lex in eval_lex if lex else False,
            'source_git_blob_verified': bool(code and trees['DAppSCAN'].get(src) == git_blob(code))})
        for index, issue in enumerate(obj['SWCs']):
            category = issue['category']
            match = re.match(r'^(SWC-\d{3})(?:-|$)', category)
            mapped = match[1] if match else ''
            dapp_counts[mapped or 'unmapped'] += 1
            finding_rows.append({'record_id': 'dappscan-record:'+sha((path+'#'+str(index)).encode()),
                'contract_id': contract_id, 'project': project, 'report_identity': '',
                'report_identity_status': 'unresolved_upstream_project_folder_only',
                'finding_id': '', 'identity_status': 'file_annotation_not_unique_report_issue',
                'raw_category': category, 'mapped_category': mapped,
                'function': issue.get('function', ''), 'line_number': issue.get('lineNumber', ''),
                'raw_path': path, 'raw_sha256': sha(raw), 'source_revision': manifests['DAppSCAN']['commit']})

    wr = sources/'smartbugs-wild'
    metadata_raw = checked_file(wr, 'contracts.csv.tar.gz', trees['smartbugs-wild'])
    with tarfile.open(fileobj=io.BytesIO(metadata_raw), mode='r:gz') as archive:
        member = archive.getmember('contracts.csv')
        # Read a named regular member; never extract an untrusted archive to disk.
        if not member.isfile():
            raise ValueError('Metadata member is not regular')
        metadata = {}
        metadata_rows = 0
        wanted_addresses = {Path(p).stem for p in trees['smartbugs-wild'] if p.startswith('contracts/') and p.endswith('.sol')}
        for row in csv.DictReader(io.TextIOWrapper(archive.extractfile(member))):
            metadata_rows += 1
            if row['address'] not in wanted_addresses:
                continue
            if row['address'] in metadata:
                raise ValueError('Duplicate address in metadata')
            metadata[row['address']] = row
    address_ids = {}
    archive_path = wr/'source.tar.gz'
    with tarfile.open(archive_path, 'r:gz') as archive:
        for member in archive:
            if not member.isfile():
                continue
            # Exact known Git-tree paths only; no filesystem extraction.
            parts = member.name.split('/', 1)
            path = parts[1] if len(parts) == 2 else ''
            if not re.fullmatch(r'contracts/0x[0-9a-fA-F]{40}\.sol', path):
                continue
            raw = archive.extractfile(member).read()
            if git_blob(raw) != trees['smartbugs-wild'].get(path):
                raise ValueError('Archive source Git blob mismatch')
            address = Path(path).stem
            h = sha(raw)
            lex = lexical_hash(raw.decode('utf-8-sig', errors='replace'))
            cid = 'smartbugs:'+address
            address_ids[address] = cid
            refs.append({'contract_id': cid, 'source': 'smartbugs-wild', 'revision': manifests['smartbugs-wild']['commit'],
                'project': '', 'address': address, 'source_path': path, 'raw_sha256': h,
                'lexical_sha256': lex or '', 'compiler_version': metadata.get(address, {}).get('compiler_version', ''),
                'compiler_status': 'upstream_metadata_not_independently_compiled',
                'chain_id': 1, 'chain_evidence': 'upstream_mainnet_BigQuery_Etherscan_address_filename_lineage',
                'strict_eligible': False, 'exclusion_reason': 'evaluation_projects_and_families_unresolved;holdout_unreserved;tool_status_unknown',
                'evaluation_raw_match': h in eval_raw, 'evaluation_lexical_match': lex in eval_lex if lex else False,
                'source_git_blob_verified': True})
    expected_sources = {p for p in trees['smartbugs-wild'] if p.startswith('contracts/') and p.endswith('.sol')}
    if len(address_ids) != len(expected_sources):
        raise ValueError('Archive source inventory incomplete')
    print('Source hashes complete:', len(refs), flush=True)
    rr = sources/'smartbugs-results'
    result_raw = checked_file(rr, 'metadata/results_wild.json', trees['smartbugs-results'])
    results = json.loads(result_raw)
    # Digest once, not once per ~427k row.
    result_hash = sha(result_raw)
    def fast_runs():
        for address, result in results.items():
            for tool, r in result['tools'].items():
                yield {'contract_id': address_ids.get(address, ''), 'address': address, 'tool': tool,
                    'tool_version': '', 'run_status': 'unknown_export_omits_execution_status',
                    'category_support': 'unknown_export_omits_support', 'source_present': address in address_ids,
                    'categories': canonical(r['categories']), 'raw_alerts': canonical(r['vulnerabilities']),
                    'source_revision': manifests['smartbugs-results']['commit'],
                    'mapping_version': 'upstream_categories@'+manifests['smartbugs-results']['commit'],
                    'raw_path': 'metadata/results_wild.json', 'raw_sha256': result_hash}
    fields = ['contract_id', 'source', 'revision', 'project', 'address', 'source_path', 'raw_sha256',
              'lexical_sha256', 'compiler_version', 'compiler_status', 'chain_id', 'chain_evidence',
              'source_git_blob_verified', 'strict_eligible', 'exclusion_reason', 'evaluation_raw_match', 'evaluation_lexical_match']
    write_csv(output/'reference_contracts.csv', fields, refs)
    write_csv(output/'audit_findings.csv', list(finding_rows[0]), finding_rows)
    run_fields = ['contract_id', 'address', 'tool', 'tool_version', 'run_status', 'category_support',
                  'source_present', 'categories', 'raw_alerts', 'source_revision', 'mapping_version', 'raw_path', 'raw_sha256']
    write_csv(output/'tool_runs.csv', run_fields, fast_runs())
    overlap = {'status': 'partial_screen_not_family_clearance', 'evaluation_inputs': evaluation_inputs,
        'target_labels_read': False, 'raw_matching_reference_rows': sum(r['evaluation_raw_match'] for r in refs),
        'lexical_matching_reference_rows': sum(r['evaluation_lexical_match'] for r in refs),
        'lexical_unknown_reference_rows': sum(not r['lexical_sha256'] for r in refs),
        'known_matching_rows': [r['contract_id'] for r in refs if r['evaluation_raw_match'] or r['evaluation_lexical_match']],
        'ast_family_audit': 'not_completed', 'project_closure': 'unresolved_evaluation_project_provenance',
        'holdout': 'not_reserved_no_new_unexposed_cohort',
        'limitations': ['Lexical screen is token identity, not semantic equivalence.',
            'Ben500 includes Dev250 sources; old full evaluation source directory also screened.',
            'No rate calculation or scientific inference allowed before full AST/project/holdout gates.']}
    (output/'overlap_audit.json').write_text(json.dumps(overlap, indent=2)+'\n')
    manifest = {'schema': 'vpd9-row-level-v1', 'version': '0.3.0', 'status': 'blocked_scientific_gates',
        'aggregate_pilot': False, 'sources': manifests, 'gates': {k: k == 'source_lineage' for k in GATES},
        'counts': {'reference_contracts': len(refs), 'wild_sources': len(address_ids),
            'wild_metadata_rows': metadata_rows, 'wild_sources_with_metadata': len(metadata), 'wild_result_addresses': len(results),
            'wild_results_without_source': len(set(results)-set(address_ids)),
            'wild_sources_without_results': len(set(address_ids)-set(results)),
            'audit_file_annotations': len(finding_rows), 'audit_unique_issues': None,
            'audit_annotation_categories': dict(sorted(dapp_counts.items())),
            'tool_export_rows': sum(len(x['tools']) for x in results.values()), 'eligible_strict_rows': 0},
        'blockers': ['DAppSCAN annotations lack unique report issue IDs and source-to-mainnet linkage.',
            'SmartBugs summary omits run status, tool revision and supported-category coverage; raw logs require separate ingestion.',
            'Evaluation project provenance and conservative AST family closure are unresolved.',
            'A new unexposed project/family-separated holdout has not been reserved.'],
        'rates_computed': False, 'verified_dictionary_written': False,
        'artifacts': {p.name: sha(p.read_bytes()) for p in sorted(output.iterdir()) if p.is_file()},
        'input_archives': {'wild_source_tar_sha256': sha(archive_path.read_bytes()), 'wild_metadata_tar_sha256': sha(metadata_raw)},
        'license_note': 'Wild Apache-2.0 excludes contract sources (original licenses retained). DAppSCAN license unknown in inspected root metadata; do not redistribute raw corpus.'}
    (output/'source_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    source_inventory(sources, output)
    finalize_audit(output)
    return json.loads((output/'source_manifest.json').read_text())


def source_inventory(sources, output):
    sources, output = Path(sources), Path(output)
    inventory = {str(p.relative_to(sources)): {'bytes': p.stat().st_size, 'sha256': sha(p.read_bytes())}
        for p in sorted(sources.rglob('*')) if p.is_file() and not p.name.endswith('.partial')}
    file = output/'source_files_manifest.json'
    file.write_text(json.dumps(inventory, indent=2)+'\n')
    m = json.loads((output/'source_manifest.json').read_text())
    m['artifacts'][file.name] = sha(file.read_bytes())
    (output/'source_manifest.json').write_text(json.dumps(m, indent=2)+'\n')


def finalize_audit(output):
    """Derive duplicate and coverage audit from durable row-level outputs."""
    output = Path(output)
    manifest = json.loads((output/'source_manifest.json').read_text())
    with (output/'reference_contracts.csv').open() as f:
        refs = list(csv.DictReader(f))
    duplicates = {}
    for source in sorted({r['source'] for r in refs}):
        rows = [r for r in refs if r['source'] == source]
        duplicates[source] = {}
        for field in ('raw_sha256', 'lexical_sha256'):
            groups = collections.defaultdict(list)
            for row in rows:
                if row[field]:
                    groups[row[field]].append(row['contract_id'])
            duplicates[source][field] = {'unique': len(groups),
                'duplicate_groups': {h: ids for h, ids in groups.items() if len(ids) > 1},
                'extra_duplicate_rows': sum(len(ids)-1 for ids in groups.values())}
    (output/'duplicate_audit.json').write_text(json.dumps(duplicates, indent=2)+'\n')
    manifest['counts'].update(dappscan_linked_source_files=sum(r['source'] == 'DAppSCAN' and bool(r['raw_sha256']) for r in refs),
        dappscan_sources_verified_against_available_git_tree=sum(r['source'] == 'DAppSCAN' and r['source_git_blob_verified'] == 'True' for r in refs))
    manifest['artifacts']['duplicate_audit.json'] = sha((output/'duplicate_audit.json').read_bytes())
    manifest['pipeline_fingerprints'] = {str(Path(__file__).name): sha(Path(__file__).read_bytes()),
        'core.py': sha(Path(__file__).with_name('core.py').read_bytes())}
    (output/'source_manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')

````

### vpd9/study.py

SHA256: `0885d18ae63d3dbbd45d6be0b488a6ceec36078de6a84e5ff197d117d0f098cc`

````python
"""Offline integration and actual-tokenizer preflight. No model loading or sync.

Scientific inference is deliberately unavailable while row-level gates fail.
Uses the established split-role prompt builder and experiment database schema.
"""
from dataclasses import replace
import json
from pathlib import Path
import time
import uuid

from . import PORTAL_ID, VERSION
from .core import CONDITIONS, FrozenConfig, load_pilot, load_verified, render, sha

QWEN_REPO = 'Qwen/Qwen2.5-Coder-3B-Instruct'
QWEN_REVISION = '488639f1ff808d1d3d0ba301aef8c11461451ec5'
PILOT_CATEGORIES = ('SWC-101', 'SWC-107', 'SWC-104', 'SWC-105', 'SWC-115',
                    'SWC-116', 'SWC-112', 'SWC-128', 'SWC-114', 'SWC-135',
                    'SWC-102', 'SWC-103', 'SWC-100')


def tokenizer():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(QWEN_REPO, revision=QWEN_REVISION, local_files_only=True)


def preflight(tok, source, metadata):
    import hf_diagnostics
    messages, text, encoded, special = hf_diagnostics.format_input(tok, source, 'split_roles', metadata or None)
    n = int(encoded['input_ids'].shape[1])
    if n + 8 > 4096:
        raise ValueError('Full rendered chat plus generation reserve exceeds 4096; no truncation')
    if source not in messages[1]['content']:
        raise ValueError('Original full code missing from prompt')
    return {'messages': messages, 'rendered_prompt': text, 'prompt_sha256': sha(text.encode()),
            'prompt_tokens': n, 'generation_reserve': 8, 'input_truncated': False,
            'add_special_tokens': special}


def run(records, dictionary, output, *, mode='preflight', allow_pilot=False, tok=None, backend=None):
    if mode not in ('mock', 'preflight'):
        # Always gate BEFORE tokenizer/model/backend initialization.
        raise ValueError('Scientific inference unavailable: resolve corpus gates and independent review first')
    if allow_pilot is not True:
        raise ValueError('Explicit pilot technical opt-in required')
    dictionary, output = Path(dictionary), Path(output)
    data = load_pilot(dictionary)
    tok = tokenizer() if tok is None else tok
    count = lambda s: len(tok(s, add_special_tokens=False, truncation=False)['input_ids'])
    # Validate every input before creating database rows or invoking the mock.
    prepared = []
    for record in records:
        raw = Path(record['path']).read_bytes()
        if sha(raw) != record['source_sha256']:
            raise ValueError('Evaluation source SHA256 mismatch')
        source = raw.decode('utf-8')
        for name in sorted(data['metrics']):
            cfg = FrozenConfig(str(dictionary), sha(dictionary.read_bytes()), name,
                selected_categories=PILOT_CATEGORIES if name == 'dappscan_readme' else ())
            for condition in CONDITIONS:
                bundle = render(source, data, replace(cfg, condition=condition), count)
                prompt = preflight(tok, source, bundle['metadata'])
                prepared.append((record, source, name, condition, bundle, prompt))
    output.mkdir(parents=True, exist_ok=False)
    manifest = {'version': VERSION, 'portal_id': PORTAL_ID, 'mode': mode,
        'status': 'pilot_only_overlap_unverified', 'demo': True, 'scientific_results': False,
        'actual_model_calls': 0, 'prepared_prompts': len(prepared), 'source_records': len(records),
        'sources': sorted(data['metrics']), 'conditions': list(CONDITIONS),
        'permutation_seed': 20261205, 'tokenizer': {'repo': QWEN_REPO, 'revision': QWEN_REVISION},
        'generation': {'do_sample': False, 'repetition_penalty': 1.0, 'max_new_tokens': 8},
        'dictionary_sha256': sha(dictionary.read_bytes()),
        'category_selection': {'dappscan_readme': list(PILOT_CATEGORIES), 'smartbugs_table7': 'all eight'},
        'category_selection_reason': '13 categories inherited from reviewed technical pilot; full 37-category text exceeds 650 tokens. No results-based selection.',
        'fingerprints': {str(p.relative_to(Path(__file__).resolve().parents[1])): sha(p.read_bytes())
            for p in [Path(__file__), Path(__file__).with_name('core.py'), Path(__file__).resolve().parents[1]/'hf_diagnostics.py',
                      Path(__file__).resolve().parents[1]/'model_handler.py', Path(__file__).resolve().parents[1]/'experiment_runner.py']},
        'limitations': ['No scientific evaluation or performance claim.',
            'Neutral matching is approximate; category-only control is shorter; residuals recorded.',
            'Mock outputs are synthetic; no AUROC/AUPRC or inferential tests reported.',
            'Not synchronized; no previous experiment database opened.']}
    if mode == 'mock':
        import experiment_runner as er
        from portal import rename_experiment
        db = output/'mock-results.sqlite3'
        er.init_db(db)
        experiments = {}
        for name in manifest['sources']:
            for condition in CONDITIONS[1:]:
                eid = 'demo-vpd9-'+uuid.uuid4().hex[:12]
                config = {'demo': True, 'split': 'demo', 'models': [2], 'metadata_types': [PORTAL_ID],
                    'unit': 'Solidity source file', 'seed': 20261205, 'owner': 'local-offline-mock',
                    'num_contracts': len(records), 'records': records, 'conditions': ['without_hint', 'with_hint'],
                    'hint_engine': 'vpd9', 'hint_version': VERSION, 'vpd9_source': name,
                    'study_arm': condition, 'scientific_status': manifest['status'], 'prompt_version': 'vpd9-split-roles-v1',
                    'dataset_sha256': sha(json.dumps(records, sort_keys=True).encode()),
                    'baseline_reuse': 'One synthetic baseline per source/record reused across four technical comparisons'}
                with er.database(db) as conn:
                    conn.execute('INSERT INTO experiments VALUES (?,?,?)', (eid, er.utcnow(), er.json_text(config)))
                rename_experiment(db, eid, 'DEMO VPD9 · '+name+' · '+condition)
                experiments[(name, condition)] = {c: er.ensure_run(db, eid, 2, 'MOCK · no Qwen inference', c)
                    for c in ('without_hint', 'with_hint')}
    calls = 0
    with (output/'prompts.jsonl').open('w') as stream:
        for record, source, name, condition, bundle, prompt in prepared:
            row = {**record, 'source_name': name, 'arm': condition,
                'hints': bundle['metadata'], 'hint_audit': bundle['audit'], **prompt,
                'status': 'preflight_only', 'prediction': None, 'score': None,
                'hint_ms': None, 'inference_ms': None, 'pipeline_ms': None}
            if mode == 'mock':
                started = time.perf_counter()
                try:
                    # Only source+metadata cross this boundary. Never record/truth.
                    result = (backend or (lambda code, hints: {'prediction': 0, 'raw_output': 'no'}))(source, bundle['metadata'])
                    if type(result.get('prediction')) is not int or result['prediction'] not in (0, 1):
                        raise ValueError('Invalid mock output')
                    row.update(result, status='ok', score=None)
                except Exception as exc:
                    row.update(status='error', prediction=None, score=None, error=str(exc))
                row.update(inference_ms=(time.perf_counter()-started)*1000, inference_id=uuid.uuid4().hex,
                    synthetic_mock=True, actual_model_calls=0)
                calls += 1
                selected = [v for (s, c), v in experiments.items() if s == name and (condition == 'baseline' or c == condition)]
                for runs in selected:
                    er.save_prediction(db, runs['without_hint' if condition == 'baseline' else 'with_hint'], row)
            stream.write(json.dumps(row, ensure_ascii=False)+'\n')
    if mode == 'mock':
        for runs in experiments.values():
            for rid in runs.values():
                er.set_run_status(db, rid, 'completed', {'synthetic': True, 'actual_model_calls': 0})
    manifest.update(mock_backend_calls=calls, journal_sha256=sha((output/'prompts.jsonl').read_bytes()))
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    return manifest

````

### scripts/acquire_vpd9_sources.py

SHA256: `0321647051a15f8acade6a88d8d14ffeb41758a95ec136a1a1e623943a85ec93`

````python
"""Fetch only pinned public research snapshots. Does not execute downloaded code.

Requires curl with system TLS verification. Archives stay in ignored local data;
no API keys, paid services, installation or synchronization are used.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from urllib.parse import quote

PINS = {
    'DAppSCAN': ('InPlusLab/DAppSCAN', '66a56619c44770e05c2db600fa6468115ff0dcd5'),
    'smartbugs-wild': ('smartbugs/smartbugs-wild', '91ec17573d3e0f42cc7d4a6d2883b941901c26e5'),
    'smartbugs-results': ('smartbugs/smartbugs-results', 'f7b1728df62740f7e043f8f86645ad3a60465793'),
}


def fetch(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name+'.partial')
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--globoff', '--location',
                    '--retry', '2', '--max-time', '300', '--output', str(partial), url], check=True)
    partial.replace(path)


def acquire(out):
    out.mkdir(parents=True, exist_ok=False)
    for key, (repo, commit) in PINS.items():
        root = out/key
        fetch(f'https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1', root/'tree.json')
        fetch(f'https://api.github.com/repos/{repo}', root/'repository-api.json')
        meta = json.loads((root/'repository-api.json').read_text())
        (root/'repository.json').write_text(json.dumps({'repo': repo, 'commit': commit,
            'license': meta.get('license'), 'default_branch': meta['default_branch'], 'size_kb': meta['size']}, indent=2))
        raw = f'https://raw.githubusercontent.com/{repo}/{commit}/'
        paths = ['README.md']
        if key == 'smartbugs-wild':
            paths += ['LICENSE', 'contracts.csv.tar.gz']
            fetch(f'https://codeload.github.com/{repo}/tar.gz/{commit}', root/'source.tar.gz')
        elif key == 'smartbugs-results':
            paths += ['LICENSE', 'metadata/results_wild.json', 'metadata/vulnerabilities.csv']
        else:
            paths += ['.gitmodules']
        for path in paths:
            fetch(raw+quote(path, safe='/'), root/path)
        if key == 'DAppSCAN':
            tree = json.loads((root/'tree.json').read_text())
            for sub in ('SWCsource', 'audit_report'):
                name = 'DAppSCAN-source/'+sub
                obj = next(x for x in tree['tree'] if x['path'] == name)
                fetch(f'https://api.github.com/repos/{repo}/git/trees/{obj["sha"]}?recursive=1', root/(sub+'-tree.json'))
            subtree = json.loads((root/'SWCsource-tree.json').read_text())
            if subtree.get('truncated'):
                raise ValueError('Truncated finding subtree')
            paths = ['DAppSCAN-source/SWCsource/'+x['path'] for x in subtree['tree'] if x['type'] == 'blob']
            def download(path):
                fetch(raw+quote(path, safe='/'), root/path)
            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(download, paths))
            linked = set()
            for path in paths:
                linked.add(json.loads((root/path).read_text())['filePath'])
            for path in linked:
                if not (root/path).resolve().is_relative_to(root.resolve()):
                    raise ValueError('Unsafe upstream source path')
            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(download, sorted(linked)))
        print('ARCHIVED', key, commit, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    acquire(parser.parse_args().output)

````

### scripts/prepare_vpd9_corpus.py

SHA256: `6ff80d413697a34d357798534e0bc073d9abfec02501c12dfe6641e26e38ff78`

````python
"""Reproduce row-level audit from archived upstream data; never run a model."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.corpus import build


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    result = build(a.sources, ROOT, a.output)
    print(json.dumps({'status': result['status'], 'counts': result['counts'], 'blockers': result['blockers']}, indent=2))

````

### scripts/run_vpd9.py

SHA256: `191e7dbb777e59bc6c002d0922509ecc99095cb18f0ab3923a2580fb4a07c3a0`

````python
"""VPD9 technical mock/preflight only. No inference, synchronization or deployment."""
import argparse
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.study import run


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--mode', choices=['preflight', 'mock'], default='preflight')
    p.add_argument('--allow-pilot-technical', action='store_true')
    p.add_argument('--dictionary', type=Path, required=True)
    p.add_argument('--output', type=Path)
    p.add_argument('--num-contracts', type=int, default=2)
    a = p.parse_args()
    if not 1 <= a.num_contracts <= 250:
        p.error('num-contracts must be between 1 and 250 exposed development sources')
    # Stable exposed development fixtures. No sampling/tuning on truth labels.
    import csv
    rows = list(csv.DictReader((ROOT/'datasets/dev250/dataset.csv').open()))[:a.num_contracts]
    records = []
    for r in rows:
        path = ROOT/'datasets/ben500/contracts'/r['contract_file']
        records.append({'contract_id': r['contract_file'], 'path': str(path), 'source_sha256': sha(path.read_bytes()),
            'project': r['project'], 'truth': int(r['is_vulnerable'].lower() in ('true', '1'))})
    output = a.output or ROOT/'.hintlab'/('vpd9-'+a.mode+'-'+uuid.uuid4().hex[:12])
    result = run(records, a.dictionary, output, mode=a.mode, allow_pilot=a.allow_pilot_technical)
    result['output'] = str(output.resolve())
    print(json.dumps(result, indent=2))

````

### tests/test_vpd9.py

SHA256: `829564612086b765922c28c6959d3bac9cf0ba1094ad15cf2a0785bda888111f`

````python
"""Scientific gates and offline integration: never download or load model weights."""
from dataclasses import replace
import csv
import json
from pathlib import Path
import tempfile
import unittest

from vpd9.core import FrozenConfig, GATES, generate, load_pilot, load_verified, render, sha
from vpd9.corpus import audit_assignments, git_blob, lexical_hash, tool_rate
from vpd9.study import PILOT_CATEGORIES, preflight, run, tokenizer

# Load optional native dependencies during collection, before legacy tests that
# snapshot/restore sys.modules. Lazy first imports inside those snapshots can
# unload NumPy's Python modules while leaving its native extension initialized.
try:
    from transformers import AutoTokenizer
    TOKENIZER_DEPENDENCIES = True
except ImportError:
    TOKENIZER_DEPENDENCIES = False

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT/'knowledge/vpd9/pilot/vulnerability_priors.json'


class GateTests(unittest.TestCase):
    def config(self, path, **kw):
        return FrozenConfig(str(path), sha(path.read_bytes()), 'dappscan_readme', **kw)

    def test_original_pilot_stays_pilot(self):
        self.assertEqual(load_pilot(PILOT)['status'], 'pilot_only_overlap_unverified')
        with self.assertRaisesRegex(ValueError, 'gate'):
            load_verified(self.config(PILOT))

    def test_status_edit_cannot_promote_pilot(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'dictionary.json'
            x = json.loads(PILOT.read_text());x['status'] = 'verified_eth_corpus'
            p.write_text(json.dumps(x))
            with self.assertRaises(ValueError):
                load_verified(self.config(p))

    def test_every_scientific_gate_required(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'dictionary.json'
            artifact = Path(d)/'rows.csv';artifact.write_text('id\n1\n')
            x = {'schema': 'vpd9-row-level-v1', 'status': 'verified_eth_corpus', 'aggregate_pilot': False,
                 'gates': {k: True for k in GATES}, 'artifacts': {'rows.csv': sha(artifact.read_bytes())}}
            for gate in GATES:
                bad = {**x, 'gates': {**x['gates'], gate: False}}
                p.write_text(json.dumps(bad))
                with self.subTest(gate=gate), self.assertRaisesRegex(ValueError, 'gate'):
                    load_verified(self.config(p))
            p.write_text(json.dumps(x))
            self.assertEqual(load_verified(self.config(p))['gates'], x['gates'])
            artifact.write_text('changed')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                load_verified(self.config(p))

    def test_expected_hash_frozen_outside_dictionary(self):
        cfg = replace(self.config(PILOT), dictionary_sha256='0'*64)
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            load_verified(cfg)

    def test_pilot_csv_and_rates_tampering_fail(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/PILOT.name
            original = (PILOT.parent/'published_counts.csv').read_bytes()
            (p.parent/'published_counts.csv').write_bytes(original)
            data = json.loads(PILOT.read_text());data['metrics']['dappscan_readme']['SWC-107']['count'] += 1
            p.write_text(json.dumps(data))
            with self.assertRaises(ValueError):load_pilot(p)
            (p.parent/'published_counts.csv').write_bytes(original+b'\n')
            with self.assertRaisesRegex(ValueError, 'SHA256'):load_pilot(p)

    def test_lexer_preserves_strings_and_token_boundaries(self):
        a = 'contract A { string x="a // b  c"; uint a; }'
        self.assertEqual(lexical_hash(a), lexical_hash(a.replace('uint a;', '/*x*/ uint\n a;')))
        self.assertNotEqual(lexical_hash(a), lexical_hash(a.replace('b  c', 'b c')))
        self.assertNotEqual(lexical_hash('uint a;'), lexical_hash('uinta;'))
        self.assertIsNone(lexical_hash('contract A { ` invalid }'))
        self.assertIsNone(lexical_hash('contract A {} /* unfinished'))

    def test_multilabel_is_unique_assignment_share(self):
        rows = [{'project': 'a', 'finding_id': 'issue1', 'categories': ['SWC-101', 'SWC-107']},
                {'project': 'a', 'finding_id': 'issue1', 'categories': ['SWC-101']},
                {'project': 'a', 'finding_id': 'issue2', 'categories': ['SWC-107']}]
        result = audit_assignments(rows)
        self.assertEqual((result['unique_findings'], result['denominator'], result['multi_label_findings']), (2, 3, 1))
        with self.assertRaises(ValueError):audit_assignments([{'project': 'a', 'categories': ['x']}])

    def test_failures_and_unsupported_analyses_are_unknown(self):
        base = {'tool': 't', 'tool_version': '1', 'supported_categories': ['r'], 'alerts': []}
        rows = [{**base, 'contract_id': 'a', 'status': 'success', 'alerts': ['r']},
                {**base, 'contract_id': 'b', 'status': 'success'},
                {**base, 'contract_id': 'c', 'status': 'timeout'},
                {**base, 'contract_id': 'd', 'status': 'success', 'supported_categories': []}]
        self.assertEqual(tool_rate(rows, 'r'), {'count': 1, 'denominator': 2, 'rate': .5, 'unknown_or_unsupported': 2})
        self.assertIsNone(tool_rate(rows, 'absent')['rate'])
        with self.assertRaises(ValueError):tool_rate(rows+[rows[0]], 'r')
        with self.assertRaises(ValueError):tool_rate(rows+[{**rows[0], 'tool': 'different'}], 'r')


@unittest.skipUnless(TOKENIZER_DEPENDENCIES, 'Requires the existing local tokenizer environment')
class ActualTokenizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tok = tokenizer()  # local_files_only and pinned revision
        cls.data = load_pilot(PILOT)

    def count(self, s):
        return len(self.tok(s, add_special_tokens=False, truncation=False)['input_ids'])

    def config(self, condition='rates'):
        return FrozenConfig(str(PILOT), sha(PILOT.read_bytes()), 'dappscan_readme',
                            condition=condition, selected_categories=PILOT_CATEGORIES)

    def test_global_source_only_and_controls_deterministic(self):
        cfg = self.config()
        a = render('contract A {}', self.data, cfg, self.count)
        self.assertEqual(a, render('contract B {}', self.data, cfg, self.count))
        perm = render('contract A {}', self.data, replace(cfg, condition='permuted'), self.count)
        self.assertEqual(perm, render('contract A {}', self.data, replace(cfg, condition='permuted'), self.count))
        def values(bundle):
            return sorted(x.split(': ', 1)[1] for x in bundle['metadata']['vpd9'].splitlines() if x.startswith('SWC-'))
        self.assertEqual(values(a), values(perm))
        self.assertNotEqual(a['metadata'], perm['metadata'])
        cat = render('contract A {}', self.data, replace(cfg, condition='categories'), self.count)
        self.assertNotIn('/1646', cat['metadata']['vpd9'])
        neutral = render('contract A {}', self.data, replace(cfg, condition='neutral'), self.count)
        self.assertLessEqual(abs(neutral['audit']['residual_tokens']), 12)
        self.assertNotIn('SWC-', neutral['metadata']['vpd9'])

    def test_full_37_category_hint_rejected_without_clipping(self):
        with self.assertRaisesRegex(ValueError, 'budget'):
            render('x', self.data, replace(self.config(), selected_categories=()), self.count)
        with self.assertRaisesRegex(ValueError, 'budget'):
            render('x', self.data, replace(self.config(), max_hint_tokens=20), self.count)

    def test_full_prompt_keeps_source_and_generation_reserve(self):
        source = 'contract A { string x="source retained"; }'
        out = preflight(self.tok, source, {'vpd9': 'weak context'})
        self.assertIn(source, out['messages'][1]['content'])
        self.assertFalse(out['input_truncated'])
        self.assertLessEqual(out['prompt_tokens']+out['generation_reserve'], 4096)
        with self.assertRaises(ValueError):preflight(self.tok, 'x'*12001, {})
        # Below character cap, above actual token cap.
        with self.assertRaises(ValueError):preflight(self.tok, 'x y '*2800, {})

    def test_offline_mock_schema_and_error_not_clean(self):
        import experiment_runner as er
        from portal import experiment_list
        with tempfile.TemporaryDirectory() as d:
            root = Path(d);p = root/'fixture.sol';p.write_text('contract Fixture {}')
            rec = {'contract_id': 'sensitive-id', 'path': str(p), 'source_sha256': sha(p.read_bytes()),
                   'truth': 1, 'project': 'sensitive-project', 'vulnerability_types': 'sensitive-label'}
            def mock(code, hints):
                self.assertNotIn('sensitive', code+json.dumps(hints))
                raise RuntimeError('injected backend failure')
            out = root/'mock'
            m = run([rec], PILOT, out, mode='mock', allow_pilot=True, tok=self.tok, backend=mock)
            self.assertEqual(m['actual_model_calls'], 0)
            self.assertEqual(m['mock_backend_calls'], 10)
            db = out/'mock-results.sqlite3'
            experiments = experiment_list(db)
            self.assertEqual(len(experiments), 8)
            self.assertTrue(all(e['config']['metadata_types'] == [10] and e['config']['demo'] for e in experiments))
            with er.database(db) as conn:
                rows = conn.execute('SELECT status,prediction FROM predictions').fetchall()
            self.assertEqual(len(rows), 16)
            self.assertTrue(all(r['status'] == 'error' and r['prediction'] is None for r in rows))
            # Mutating labels does not affect prompts, but original target source hash is checked.
            m2 = run([{**rec, 'truth': 0, 'project': 'other'}], PILOT, root/'preflight',
                     mode='preflight', allow_pilot=True, tok=self.tok)
            a = [json.loads(x)['prompt_sha256'] for x in (out/'prompts.jsonl').read_text().splitlines()]
            b = [json.loads(x)['prompt_sha256'] for x in (root/'preflight/prompts.jsonl').read_text().splitlines()]
            self.assertEqual(a, b)
            p.write_text('changed source')
            with self.assertRaisesRegex(ValueError, 'SHA256'):
                run([rec], PILOT, root/'bad', allow_pilot=True, tok=self.tok)

    def test_no_opt_in_and_no_scientific_mode(self):
        with tempfile.TemporaryDirectory() as d:
            for mode, opt in [('mock', False), ('scientific', True)]:
                with self.assertRaises(ValueError):
                    run([], PILOT, Path(d)/mode, mode=mode, allow_pilot=opt, tok=self.tok)


if __name__ == '__main__':
    unittest.main()

````

### tests/test_vpd9_portal.py

SHA256: `b145ebdb354e0f6cede4f349f305de5064700effeaeb75403abc11043770eea3`

````python
"""Shared VPD9 status assets keep the existing authentication boundary."""
import io
import json
from pathlib import Path
import tempfile
import unittest

import portal
from shared.access import Access, password_hash, token_hash
from shared.store import Store
from shared_portal import Application


class VpdPortalTests(unittest.TestCase):
    def test_status_and_report_assets_require_authentication(self):
        original = portal.database
        try:
            with tempfile.TemporaryDirectory() as d:
                access = Access({'researcher': {'password_hash': password_hash('fixture-only'),
                    'token_hash': token_hash('fixture-token')}}, 'session-fixture-'+'x'*40)
                app = Application(Store(Path(d)/'central.sqlite3'), access, 'http://127.0.0.1:8790')
                for path in ('/vpd9.html', '/vpd9-summary.json'):
                    env = {'PATH_INFO': path, 'REQUEST_METHOD': 'GET', 'wsgi.input': io.BytesIO(b'')}
                    self.assertEqual(app.dispatch(env)[0], 302)
                    env.update(HTTP_AUTHORIZATION='Bearer fixture-token', HTTP_X_HINTLAB_USER='researcher')
                    status, kind, body, headers = app.dispatch(env)
                    self.assertEqual(status, 200)
                    if path.endswith('.json'):
                        data = json.loads(body)
                        self.assertEqual(data['portal_id'], 10)
                        self.assertEqual(data['scientific_status'], 'blocked_scientific_gates')
                        self.assertEqual(data['actual_model_calls'], 0)
                    else:
                        self.assertIn('VPD9', body.decode())
                        self.assertIn('חסום לניסוי מדעי', body.decode())
        finally:
            portal.database = original


if __name__ == '__main__':
    unittest.main()

````

### portal_assets/vpd9.html

SHA256: `0b8e21b8096b05f44af881507ddbe00224567ca9f20b902f7796fc65ab8fcc24`

````html
<!doctype html>
<html lang="he" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>HintLab — VPD9</title>
  <style>
    :root{color-scheme:light dark;--page:light-dark(#f3f6fa,#121a26);--panel:light-dark(#fff,#1d2939);--ink:light-dark(#17263c,#eef4fc);--line:light-dark(#dce4ed,#425268);--link:light-dark(#1763a0,#9cceff)}
    body{font:17px/1.8 system-ui,Arial;background:var(--page);color:var(--ink);margin:0}
    main{max-width:1000px;margin:auto;padding:28px 22px}h1,h2{line-height:1.3}h2{font-size:1.2em}
    section{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:22px;margin:18px 0}
    table{width:100%;border-collapse:collapse}td,th{text-align:right;padding:10px;border-bottom:1px solid var(--line)}
    a{color:var(--link)}.scroll{overflow:auto}.gate{border-inline-start:5px solid var(--link)}
    .steps{display:flex;flex-wrap:wrap;gap:12px;padding:0;list-style:none}.steps li{padding:10px;border:1px solid var(--line);border-radius:8px}
    code{direction:ltr;unicode-bidi:isolate}p{max-width:80ch}
  </style>
</head>
<body><main>
  <a href="/">חזרה לפורטל</a>
  <h1>VPD9 · רמז 10</h1>
  <p>מילון שיעורים היסטוריים · גרסה 0.3.0 · 5 בדצמבר 2026</p>
  <section class="gate">
    <h2>חסום לניסוי מדעי · חיבור טכני הושלם</h2>
    <p>נתוני המקור הורדו ונבדקו ברמת שורה. טרם הושלמו קישור לפריסות Mainnet, זהות ממצאי ביקורת, כיסוי הצלחת הכלים והפרדת משפחות ו־holdout. לא הופק מילון מאומת ולא בוצעו חיזויים.</p>
    <ol class="steps" aria-label="התקדמות"><li>✓ שחזור פיילוט</li><li>✓ ארכוב מקורות</li><li>✓ טבלאות ברמת שורה</li><li>✓ בדיקות טכניות</li><li>חסום: אישור מדעי</li></ol>
  </section>
  <section>
    <h2>מה הרמז מוסיף?</h2>
    <p>טקסט קבוע עם שיעורי תיוג ביקורת או התראות של כלים בקורפוס היסטורי. אותו רמז ניתן לכל קוד; אין מסווג נוסף ואין בחירה לפי תווית אמת. DAppSCAN ו־SmartBugs נשמרים כמקורות נפרדים.</p>
    <p><strong>שיעור התראות אינו הסתברות אמיתית לחולשה בחוזה.</strong> היעדר דיווח או כשל של כלי אינם עדות לבטיחות. המודל צריך להכריע לפי הקוד.</p>
  </section>
  <section>
    <h2>מה נמצא במקורות?</h2>
    <div class="scroll"><table><thead><tr><th>מקור</th><th>יחידה וספירה מקומית</th><th>מגבלה</th></tr></thead><tbody>
      <tr><td>DAppSCAN</td><td>948 קובצי קוד; 1,646 תיוגי SWC</td><td>זהות ממצא ייחודי ופריסת Mainnet אינן מוכחות</td></tr>
      <tr><td>SmartBugs Wild</td><td>47,398 קובצי קוד</td><td>מקורות היסטוריים; משפחות ופרויקטים דורשים הפרדה</td></tr>
      <tr><td>תוצאות SmartBugs</td><td>47,451 כתובות; 329,896 רשומות כלי</td><td>120 כתובות ללא מקור; 67 מקורות ללא תוצאה; סטטוס הרצה חסר בסיכום</td></tr>
    </tbody></table></div>
    <p>בסריקה מול 500 מקורות Ben500 ו־16,670 קבצים במאגר ההערכה הישן נמצאו 947 שורות מקור זהות בבייטים ו־1,016 שורות תואמות לאחר נרמול טוקנים. הספירות חופפות זו לזו. בדיקה זו אינה אישור להיעדר חפיפת AST או פרויקטים.</p>
  </section>
  <section>
    <h2>חמש בקרות לכל מקור</h2>
    <p>קוד בלבד · טקסט כללי באורך דומה · שמות קטגוריות ללא מספרים · שיעורים מקוריים · שיעורים מעורבבים עם seed קבוע. סדר השדות, יחידות הספירה והמכנים נשמרים. הבקרות פעילות ואינן פלצבו מוכח.</p>
    <p>בדיקת הקלט משתמשת בטוקנייזר Qwen המקומי בגרסה קבועה, עד 650 טוקנים לרמז ועד 4,096 לקלט עם מקום לפלט. חריגה יוצרת שגיאה מפורשת. הטקסט המלא של 37 קטגוריות DAppSCAN חורג מהתקציב; בפיילוט הטכני מוצגות 13 הקטגוריות שנבחרו בחבילה המקורית.</p>
  </section>
  <section>
    <h2>הפעלה מהפורטל</h2>
    <p>בחירת רמז 10 מכינה פקודת בדיקת קלט בלבד, ללא טעינת משקולות, חיזוי או סנכרון. תוצאות mock נשמרות במסד DEMO מקומי נפרד ואינן תוצאות מודל. רמז 9 הקודם נשאר Audit Dictionary.</p>
    <p><a href="/vpd9-summary.json">סיכום מקורות, מצב ותנאי סף</a></p>
  </section>
</main></body></html>

````

### portal_assets/vpd9-summary.json

SHA256: `fd3eec19f803eb8d52fc05136ee85a47c683e9c2bccea12ddb0279d0d4243bc6`

````json
{
  "name": "VPD9",
  "portal_id": 10,
  "version": "0.3.0",
  "scientific_status": "blocked_scientific_gates",
  "aggregate_pilot_status": "pilot_only_overlap_unverified",
  "actual_model_calls": 0,
  "deployed": false,
  "counts": {
    "reference_contracts": 48346,
    "wild_sources": 47398,
    "wild_metadata_rows": 972975,
    "wild_sources_with_metadata": 47398,
    "wild_result_addresses": 47451,
    "wild_results_without_source": 120,
    "wild_sources_without_results": 67,
    "audit_file_annotations": 1646,
    "audit_unique_issues": null,
    "audit_annotation_categories": {
      "SWC-100": 75,
      "SWC-101": 204,
      "SWC-102": 115,
      "SWC-103": 105,
      "SWC-104": 116,
      "SWC-105": 42,
      "SWC-106": 3,
      "SWC-107": 138,
      "SWC-108": 36,
      "SWC-109": 1,
      "SWC-110": 7,
      "SWC-111": 11,
      "SWC-112": 12,
      "SWC-113": 30,
      "SWC-114": 86,
      "SWC-115": 8,
      "SWC-116": 65,
      "SWC-117": 4,
      "SWC-118": 3,
      "SWC-119": 34,
      "SWC-120": 23,
      "SWC-121": 3,
      "SWC-122": 5,
      "SWC-123": 14,
      "SWC-124": 9,
      "SWC-125": 4,
      "SWC-126": 9,
      "SWC-128": 103,
      "SWC-129": 22,
      "SWC-131": 51,
      "SWC-132": 2,
      "SWC-133": 3,
      "SWC-134": 12,
      "SWC-135": 291
    },
    "tool_export_rows": 329896,
    "eligible_strict_rows": 0,
    "dappscan_linked_source_files": 948,
    "dappscan_sources_verified_against_available_git_tree": 817
  },
  "overlap": {
    "raw_matching_reference_rows": 947,
    "lexical_matching_reference_rows": 1016,
    "lexical_unknown_reference_rows": 12
  },
  "gates": {
    "source_lineage": true,
    "mainnet_source_linkage": false,
    "issue_identity": false,
    "tool_success_coverage": false,
    "evaluation_project_family_exclusion": false,
    "holdout_reserved": false
  },
  "blockers": [
    "DAppSCAN annotations lack unique report issue IDs and source-to-mainnet linkage.",
    "SmartBugs summary omits run status, tool revision and supported-category coverage; raw logs require separate ingestion.",
    "Evaluation project provenance and conservative AST family closure are unresolved.",
    "A new unexposed project/family-separated holdout has not been reserved."
  ],
  "claims": [
    "Historical annotations and tool flags are not validated vulnerability prevalence.",
    "No validated reference dictionary or scientific results produced."
  ],
  "technical_conditions": [
    "baseline",
    "neutral",
    "categories",
    "rates",
    "permuted"
  ]
}

````

### knowledge/vpd9/pilot/published_counts.csv

SHA256: `39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf`

````csv
source,category,count,denominator,unit
dappscan_readme,SWC-135,291,1646,reported_weakness_record
dappscan_readme,SWC-101,204,1646,reported_weakness_record
dappscan_readme,SWC-107,138,1646,reported_weakness_record
dappscan_readme,SWC-104,116,1646,reported_weakness_record
dappscan_readme,SWC-102,115,1646,reported_weakness_record
dappscan_readme,SWC-103,105,1646,reported_weakness_record
dappscan_readme,SWC-128,103,1646,reported_weakness_record
dappscan_readme,SWC-114,86,1646,reported_weakness_record
dappscan_readme,SWC-100,75,1646,reported_weakness_record
dappscan_readme,SWC-116,65,1646,reported_weakness_record
dappscan_readme,SWC-131,51,1646,reported_weakness_record
dappscan_readme,SWC-105,42,1646,reported_weakness_record
dappscan_readme,SWC-108,36,1646,reported_weakness_record
dappscan_readme,SWC-119,34,1646,reported_weakness_record
dappscan_readme,SWC-113,30,1646,reported_weakness_record
dappscan_readme,SWC-120,23,1646,reported_weakness_record
dappscan_readme,SWC-129,22,1646,reported_weakness_record
dappscan_readme,SWC-123,14,1646,reported_weakness_record
dappscan_readme,SWC-134,12,1646,reported_weakness_record
dappscan_readme,SWC-112,12,1646,reported_weakness_record
dappscan_readme,SWC-111,11,1646,reported_weakness_record
dappscan_readme,SWC-126,9,1646,reported_weakness_record
dappscan_readme,SWC-124,9,1646,reported_weakness_record
dappscan_readme,SWC-115,8,1646,reported_weakness_record
dappscan_readme,SWC-110,7,1646,reported_weakness_record
dappscan_readme,SWC-122,5,1646,reported_weakness_record
dappscan_readme,SWC-125,4,1646,reported_weakness_record
dappscan_readme,SWC-117,4,1646,reported_weakness_record
dappscan_readme,SWC-133,3,1646,reported_weakness_record
dappscan_readme,SWC-121,3,1646,reported_weakness_record
dappscan_readme,SWC-118,3,1646,reported_weakness_record
dappscan_readme,SWC-106,3,1646,reported_weakness_record
dappscan_readme,SWC-132,2,1646,reported_weakness_record
dappscan_readme,SWC-109,1,1646,reported_weakness_record
dappscan_readme,SWC-136,0,1646,reported_weakness_record
dappscan_readme,SWC-130,0,1646,reported_weakness_record
dappscan_readme,SWC-127,0,1646,reported_weakness_record
smartbugs_table7,access_control,3801,47518,contract_flagged_in_category
smartbugs_table7,arithmetic,37597,47518,contract_flagged_in_category
smartbugs_table7,denial_of_service,12419,47518,contract_flagged_in_category
smartbugs_table7,front_running,8161,47518,contract_flagged_in_category
smartbugs_table7,reentrancy,14747,47518,contract_flagged_in_category
smartbugs_table7,time_manipulation,4069,47518,contract_flagged_in_category
smartbugs_table7,unchecked_low_level_calls,14656,47518,contract_flagged_in_category
smartbugs_table7,unknown_unknowns,28355,47518,contract_flagged_in_category

````

### knowledge/vpd9/pilot/vulnerability_priors.json

SHA256: `c659cef8205f0a13d743207a435e4cdde63161b4f0c0f6aa19575e534cf99ffa`

````json
{
  "chain_scope": "Ethereum-oriented historical corpora; strict Mainnet provenance and overlap unverified",
  "input_sha256": "39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf",
  "metrics": {
    "dappscan_readme": {
      "SWC-100": {
        "count": 75,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.04556500607533415,
        "unit": "reported_weakness_record"
      },
      "SWC-101": {
        "count": 204,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.12393681652490887,
        "unit": "reported_weakness_record"
      },
      "SWC-102": {
        "count": 115,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.06986634264884568,
        "unit": "reported_weakness_record"
      },
      "SWC-103": {
        "count": 105,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0637910085054678,
        "unit": "reported_weakness_record"
      },
      "SWC-104": {
        "count": 116,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.07047387606318348,
        "unit": "reported_weakness_record"
      },
      "SWC-105": {
        "count": 42,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.02551640340218712,
        "unit": "reported_weakness_record"
      },
      "SWC-106": {
        "count": 3,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0018226002430133657,
        "unit": "reported_weakness_record"
      },
      "SWC-107": {
        "count": 138,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.08383961117861483,
        "unit": "reported_weakness_record"
      },
      "SWC-108": {
        "count": 36,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.02187120291616039,
        "unit": "reported_weakness_record"
      },
      "SWC-109": {
        "count": 1,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0006075334143377885,
        "unit": "reported_weakness_record"
      },
      "SWC-110": {
        "count": 7,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.00425273390036452,
        "unit": "reported_weakness_record"
      },
      "SWC-111": {
        "count": 11,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.006682867557715674,
        "unit": "reported_weakness_record"
      },
      "SWC-112": {
        "count": 12,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.007290400972053463,
        "unit": "reported_weakness_record"
      },
      "SWC-113": {
        "count": 30,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.018226002430133656,
        "unit": "reported_weakness_record"
      },
      "SWC-114": {
        "count": 86,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.05224787363304982,
        "unit": "reported_weakness_record"
      },
      "SWC-115": {
        "count": 8,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.004860267314702308,
        "unit": "reported_weakness_record"
      },
      "SWC-116": {
        "count": 65,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.03948967193195626,
        "unit": "reported_weakness_record"
      },
      "SWC-117": {
        "count": 4,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.002430133657351154,
        "unit": "reported_weakness_record"
      },
      "SWC-118": {
        "count": 3,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0018226002430133657,
        "unit": "reported_weakness_record"
      },
      "SWC-119": {
        "count": 34,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.020656136087484813,
        "unit": "reported_weakness_record"
      },
      "SWC-120": {
        "count": 23,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.013973268529769137,
        "unit": "reported_weakness_record"
      },
      "SWC-121": {
        "count": 3,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0018226002430133657,
        "unit": "reported_weakness_record"
      },
      "SWC-122": {
        "count": 5,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.003037667071688943,
        "unit": "reported_weakness_record"
      },
      "SWC-123": {
        "count": 14,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.00850546780072904,
        "unit": "reported_weakness_record"
      },
      "SWC-124": {
        "count": 9,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0054678007290400975,
        "unit": "reported_weakness_record"
      },
      "SWC-125": {
        "count": 4,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.002430133657351154,
        "unit": "reported_weakness_record"
      },
      "SWC-126": {
        "count": 9,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0054678007290400975,
        "unit": "reported_weakness_record"
      },
      "SWC-127": {
        "count": 0,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0,
        "unit": "reported_weakness_record"
      },
      "SWC-128": {
        "count": 103,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.06257594167679223,
        "unit": "reported_weakness_record"
      },
      "SWC-129": {
        "count": 22,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.013365735115431349,
        "unit": "reported_weakness_record"
      },
      "SWC-130": {
        "count": 0,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0,
        "unit": "reported_weakness_record"
      },
      "SWC-131": {
        "count": 51,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.030984204131227218,
        "unit": "reported_weakness_record"
      },
      "SWC-132": {
        "count": 2,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.001215066828675577,
        "unit": "reported_weakness_record"
      },
      "SWC-133": {
        "count": 3,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0018226002430133657,
        "unit": "reported_weakness_record"
      },
      "SWC-134": {
        "count": 12,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.007290400972053463,
        "unit": "reported_weakness_record"
      },
      "SWC-135": {
        "count": 291,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.1767922235722965,
        "unit": "reported_weakness_record"
      },
      "SWC-136": {
        "count": 0,
        "denominator": 1646,
        "metric_kind": "reported_finding_share",
        "rate": 0.0,
        "unit": "reported_weakness_record"
      }
    },
    "smartbugs_table7": {
      "access_control": {
        "count": 3801,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.07999074035102488,
        "unit": "contract_flagged_in_category"
      },
      "arithmetic": {
        "count": 37597,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.791215960267688,
        "unit": "contract_flagged_in_category"
      },
      "denial_of_service": {
        "count": 12419,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.2613535923229092,
        "unit": "contract_flagged_in_category"
      },
      "front_running": {
        "count": 8161,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.1717454438318111,
        "unit": "contract_flagged_in_category"
      },
      "reentrancy": {
        "count": 14747,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.31034555326402624,
        "unit": "contract_flagged_in_category"
      },
      "time_manipulation": {
        "count": 4069,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.0856307083631466,
        "unit": "contract_flagged_in_category"
      },
      "unchecked_low_level_calls": {
        "count": 14656,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.30843048949871626,
        "unit": "contract_flagged_in_category"
      },
      "unknown_unknowns": {
        "count": 28355,
        "denominator": 47518,
        "metric_kind": "historical_tool_alert_rate",
        "rate": 0.5967212424765352,
        "unit": "contract_flagged_in_category"
      }
    }
  },
  "sources": {
    "dappscan_readme": {
      "denominator": 1646,
      "metric_kind": "reported_finding_share",
      "scope": "Published SWC records; not contract prevalence; paper denominator differs",
      "source_revision": null,
      "url": "https://github.com/InPlusLab/DAppSCAN/blob/main/README.md"
    },
    "smartbugs_table7": {
      "denominator": 47518,
      "metric_kind": "historical_tool_alert_rate",
      "scope": "Full historical cohort; successful-analysis denominator unavailable; not true prevalence",
      "source_revision": "ICSE 2020 Table 7",
      "url": "https://arxiv.org/abs/1910.10601"
    }
  },
  "status": "pilot_only_overlap_unverified",
  "version": "0.2-reviewed-aggregate"
}

````

## נספח ו — דוגמאות משורות הנתונים

דוגמאות אלו אינן מדגם סטטיסטי. השדות החסרים נשמרים כריקים/unknown.

### reference_contracts.csv

```json
[
  {
    "contract_id": "dappscan:848b18bd22a306e3314c357fcc5c62787ddb9784603e8b30a9af2f99b73f0732",
    "source": "DAppSCAN",
    "revision": "66a56619c44770e05c2db600fa6468115ff0dcd5",
    "project": "Ackee_Blockchain-GoodGhosting",
    "address": "",
    "source_path": "DAppSCAN-source/contracts/Ackee_Blockchain-GoodGhosting/goodghosting-protocol-v1-dfda8d5d5990abb7f352bc9358ac950dce1bd677/goodghosting-protocol-v1-dfda8d5d5990abb7f352bc9358ac950dce1bd677/contracts/GoodGhosting.sol",
    "raw_sha256": "1a5ac07517d791a0255842dd7008ce41645794c4cc5e5d039efae345ec7ef96c",
    "lexical_sha256": "607eab56a2c0dad70ed368f52ca932717d2bbeacf5e6eb9fac84c8437b530b21",
    "compiler_version": "",
    "compiler_status": "",
    "chain_id": "",
    "chain_evidence": "unknown",
    "source_git_blob_verified": "True",
    "strict_eligible": "False",
    "exclusion_reason": "source_to_mainnet_deployment_unverified",
    "evaluation_raw_match": "True",
    "evaluation_lexical_match": "True"
  },
  {
    "contract_id": "smartbugs:0x0000000000027f6d87be8ade118d9ee56767d993",
    "source": "smartbugs-wild",
    "revision": "91ec17573d3e0f42cc7d4a6d2883b941901c26e5",
    "project": "",
    "address": "0x0000000000027f6d87be8ade118d9ee56767d993",
    "source_path": "contracts/0x0000000000027f6d87be8ade118d9ee56767d993.sol",
    "raw_sha256": "c765ae7eb9bdf8be058a4c0579295336030c30c7244e75c7ec7617037c66fb76",
    "lexical_sha256": "c52e9a634e124f36d08b6e3d22e1b6040b521a9723e62faa76a82d28f8947913",
    "compiler_version": "v0.4.23+commit.124ca40d",
    "compiler_status": "upstream_metadata_not_independently_compiled",
    "chain_id": "1",
    "chain_evidence": "upstream_mainnet_BigQuery_Etherscan_address_filename_lineage",
    "source_git_blob_verified": "True",
    "strict_eligible": "False",
    "exclusion_reason": "evaluation_projects_and_families_unresolved;holdout_unreserved;tool_status_unknown",
    "evaluation_raw_match": "False",
    "evaluation_lexical_match": "False"
  }
]
```

### audit_findings.csv

```json
[
  {
    "record_id": "dappscan-record:248db135ff943b46762cce1250377ae0226ab1092a1237cbc1f3e0cda5d601bb",
    "contract_id": "dappscan:848b18bd22a306e3314c357fcc5c62787ddb9784603e8b30a9af2f99b73f0732",
    "project": "Ackee_Blockchain-GoodGhosting",
    "report_identity": "",
    "report_identity_status": "unresolved_upstream_project_folder_only",
    "finding_id": "",
    "identity_status": "file_annotation_not_unique_report_issue",
    "raw_category": "SWC-102-Outdated Compiler Version",
    "mapped_category": "SWC-102",
    "function": "N/A",
    "line_number": "L3",
    "raw_path": "DAppSCAN-source/SWCsource/Ackee_Blockchain-GoodGhosting/goodghosting-protocol-v1-dfda8d5d5990abb7f352bc9358ac950dce1bd677/goodghosting-protocol-v1-dfda8d5d5990abb7f352bc9358ac950dce1bd677/contracts/GoodGhosting.json",
    "raw_sha256": "52d8c68ff5522ce32806bbffc124e3b3982da654480484ab564312339852b7cc",
    "source_revision": "66a56619c44770e05c2db600fa6468115ff0dcd5"
  }
]
```

### tool_runs.csv

```json
[
  {
    "contract_id": "smartbugs:0x8d12a197cb00d4747a1fe03395095ce2a5cc6819",
    "address": "0x8d12a197cb00d4747a1fe03395095ce2a5cc6819",
    "tool": "mythril",
    "tool_version": "",
    "run_status": "unknown_export_omits_execution_status",
    "category_support": "unknown_export_omits_support",
    "source_present": "True",
    "categories": "{}",
    "raw_alerts": "{}",
    "source_revision": "f7b1728df62740f7e043f8f86645ad3a60465793",
    "mapping_version": "upstream_categories@f7b1728df62740f7e043f8f86645ad3a60465793",
    "raw_path": "metadata/results_wild.json",
    "raw_sha256": "ba4e9acc0b1d22407bca4acc9fdd742c12503ad26d20968cb6095f1d5e115254"
  }
]
```
