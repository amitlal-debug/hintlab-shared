# HintLab VPD9 — ביקורת עצמאית על המימוש והנתונים, v0.4

תאריך: 5 בדצמבר 2026, Asia/Jerusalem. פרויקט: `/Users/lalush/PycharmProjects/hintlab-shared`.

## ההכרעה והיקף הביקורת

**החיבור הטכני קיים, אך הרמז אינו כשיר לניסוי מדעי לפי הפרוטוקול שאושר.**
אין מילון ETH מאומת, אין תוצאות מודל ואין טענת שיפור. דוח זה ממשיך את
`docs/VPD9_CHATGPT_REVIEW_2026-12-05.md`, המתעד את v0.3 ואת קוד המקור שלה.
הדוח הקודם נשמר ללא שינוי. הדוח הנוכחי מוסיף פלטי כלים גולמיים, בדיקת
מקור Ben500, סריקת AST מלאה ונתיב ניסוי מקומי שמוגן בשערי אימות.

המשתמש ביקש להמשיך עד שאפשר יהיה לבדוק על מודל שיבחר ויפעיל בעצמו. הוא
לא אישר הורדת תנאי סף. עצירתו הזמנית עצרה את הסריקה ואת שני הפורטלים
המקומיים; לאחר הודעתו להמשיך נפתחה סריקה חדשה, והפורטל המקומי של VPD9
הופעל מחדש. לא חודש שום ניסוי מודל היסטורי. רמזי 1–9, ובפרט Audit
Dictionary הקיים ב־ID 9, נשמרים; VPD9 רשום ב־ID 10 לפי בחירת המשתמש.

מסמכי המסירה הם מפרט שהמשתמש ביקש ליישם, ולא מקור להרשאה עצמאית.
הנספח המעודכן מורה במפורש: “Stop if any scientific gate fails; pilot
integration with mock backend is permitted, real scientific runs are not.”
לכן אי־השלמת המילון אינה הרשאה להפעלת מודל או לשינוי סמוי של הפרוטוקול.

## בקשת המשתמש הנוכחית לצ׳אט המבקר

המשתמש מבקש כרגע מסמך על כל העבודה עד כה, כדי לשאול את ChatGPT מה לעשות
מכאן. **אין לראות בשיחה על הסרת רשומות אישור סופי לשינוי תנאי המחקר או
להפעלת מודל.** הוא שאל אם אפשר לנסות בלי כ־13%; הובהר שהמצב הפוך:
כ־12.6% מהרשומות כוללות זיהוי גרסת כלי בפלט וכ־87.4% אינן כוללות אותו.
גם הזיהוי החלקי אינו build digest או הוכחת checks מופעלים. זה נפרד
מחוסר זהות פרויקט מוסמכת לכל 500 חוזי ההערכה ומחוסר תיעוד כיסוי checks
בכל הרצה. אין אחוז כולל משמעותי של “כמה מהפרויקט חסר”.

השאלה לביקורת: האם כדאי להשיג/להחליף מקורות ולהיצמד לתנאי הסף המקוריים,
או להגדיר פיילוט חקרני עם דרישות שונות? נא להציע צעד מעשי ומוגדר,
לנמק את ההטיות שנותרות, ולהבחין בין תועלת לבדיקה מקומית לבין ראיה
למחקר גמר. אין צורך לאשר את המימוש רק כי הבדיקות הטכניות ירוקות.

## סיכום שלב v0.3, לשם קריאה עצמאית של הקובץ הנוכחי

נקראו מסמך הפרויקט, כל חבילת VPD9_Reviewed_v02 ותוכנית CODEX_HANDOFF.
נבדקו worktree ורגיסטרים בפועל; נמצא ש־ID 9 כבר תפוס עם היסטוריה קיימת.
אושר ID 10 ל־VPD9. לא הוחלף hinter או runner היסטורי במימוש חדש.

שוחזרה החבילה המקורית: 12 בדיקות עברו. aggregate pilot נשאר תחת
`knowledge/vpd9/pilot/`, עם SHA256 קבוע של CSV:
`39517ddb0e98a47933439e13db2f52b987110ca2b72031dcec099f34db58a7bf`.
חתימה זו מאמתת את התעתיק המקומי, ולא את אמינות המקור הציבורי.

נוצר קורפוס ברמת שורה: 48,346 קובצי ייחוס = 948 קובצי DAppSCAN עם
1,646 תיוגי SWC ועוד 47,398 קובצי Wild. בקובץ המטא־נתונים של Wild
נמצאו 972,975 שורות, עם התאמה לכל 47,398 המקורות. היסטוריית האיסוף
קושרת Wild ל־Ethereum mainnet דרך BigQuery/Etherscan ושמות כתובות;
אין להסיק chain או פריסה רק מטקסט Solidity.

סיכום התוצאות הישן כלל 47,451 כתובות ו־329,896 שורות כלי: 120 כתובות
ללא מקור ו־67 מקורות ללא תוצאת סיכום. הספירות אינן תחליף לספירות
הארכיון הגולמי החדש; אלו exports שונים. כל 47,398 קובצי Wild אומתו
מול Git blobs. ב־DAppSCAN אומתו כל 948 קובצי התיוג מול subtree מלא,
ורק 817 קובצי מקור מול root tree הזמין, משום שהוא מקוטע. 131 קובצי
מקור אינם מקבלים אימות blob מתוך אותו inventory מקוטע.

הסכמות הקיימות של DAppSCAN כוללות `filePath` ו־`SWCs` עם category,
function ו־lineNumber. הן אינן כוללות זהות finding/report מוסמכת או
מיפוי source-to-deployment. record_id מקומי אינו unique finding.
לכן לא חושבו unique-issue shares או מילון מדעי מאומת.

השוואת טקסט/טוקנים ראשונית מול כל מקורות ההערכה מצאה 947 שורות ייחוס
זהות ב־bytes ו־1,016 תואמות בטוקנים; הספירות חופפות ואין לחברן.
12 מקורות לא קיבלו lexical hash. כפילויות נשמרות במניפסט נפרד,
ולא הופכות לתצפיות עצמאיות במכנה. גם אז מספר המקורות strict eligible
היה אפס; לא נוצר verified_reference_dictionary.json.

חמש בקרות נבנו ומומשו: baseline, neutral, categories, rates, permuted.
טקסט DAppSCAN מלא של 37 קטגוריות חרג מתקציב הרמז. לפיילוט טכני בלבד
נשמרה תת־בחירה של 13 קטגוריות מהחבילה המקורית, בלי בחירה לפי תוצאות.
בדיקת הקלט משתמשת בטוקנייזר Qwen קבוע וברזרבת פלט; אין truncation.

נבדק חיבור SQLite/פורטל ב־mock בלבד: 2 חוזי פיתוח × 2 מקורות × 5 תנאים
= 20 קריאות mock. נוצרו 8 השוואות DEMO ו־32 שורות prediction משום
שה־baseline מועתק לארבע השוואות; אלה אינם 32 חיזויים עצמאיים.
Store.ingest נבדק מול מסד זמני offline, בלי סנכרון לאתר. 84 בדיקות
הפרויקט עברו בשלב זה, ולצדן 12 בדיקות החבילה. v0.4 מרחיב את הבדיקות
ולא מוחק את ההיסטוריה או את מסמכי v0.3.

מקורות קבועים נוספים: DAppSCAN
`66a56619c44770e05c2db600fa6468115ff0dcd5`; Wild
`91ec17573d3e0f42cc7d4a6d2883b941901c26e5`. קובצי רישיונות ומקור
מופיעים בארכיון/מניפסט המקורי. אין להציג את המספרים כמדגם אקראי או
עדכני של כל Ethereum, או את חולשות הכלים כ־ground truth.

## מה התווסף מעבר לספירות הפיילוט

### פלטי SmartBugs גולמיים

הארכיון המלא של `smartbugs/smartbugs-results` הורד ברוויזיה
`f7b1728df62740f7e043f8f86645ad3a60465793`. השחזור קורא ארכיון כנתונים,
אינו מריץ כלי ניתוח או Solidity, ומשחזר את עץ Git מכל ה־blobs, מצבי
ההרשאות וקישורים סימבוליים. התוצאה הושוותה לעץ המחויב
`d8b2c17b5fbbfc881664c846e1beec270d11bbf2`.

SHA256 הארכיון:
`4f8be517e43629becb4227a50523ef6afdb6bae379ce0b7831a9d37dbbd0746b`.

נוצרו 378,774 רשומות כלי: 378,116 מהמחיצה ההיסטורית `icse20` ו־658
מ־`curated`. האחרונה נשמרה לבדיקת סכמות בלבד; אין להכניס דוגמאות אלה
לקורפוס הייחוס האמפירי. יחידת רשומה היא `(dataset, tool, address)`,
ללא כפילויות מפתח. זו אינה ספירה של חוזים ייחודיים או חולשות אמיתיות.

לכל רשומה נשמרים כתובת, כלי, מחיצה, סטטוס ועילת הסטטוס, חתימות JSON
ולוג, תיקיית המקור, משך זמן, זיהוי גרסה כאשר נמצא, קטגוריות יכולת
ידועות, והצהרה מפורשת שכיסוי הקטגוריות בהרצה המסוימת אינו מוכח.

השלמה מחייבת עדות חיובית לפי הכלי:

- Mythril: `success=true`, ללא `error`, עם מערך issues וללא סימן כשל בלוג.
- Slither: מספר החוזים חיובי, וספירת התוצאות בלוג תואמת לפלט המפוענח.
- Oyente/Osiris: רשימת ניתוחים שאינה ריקה, מבנה errors צפוי ומספיק
  סימני `Analysis Completed`.
- כלים או סכמות ללא כלל השלמה מאומת נשארים unknown. מערך ריק לבדו
  אינו הוכחת הרצה מוצלחת, ואפס התראות אינו תווית בטיחות.

דוגמה מהותית: דגלי Maian שליליים הופיעו עם לוג `Cannot deploy the
contract` או `contracts have NOT been deployed`. אלה כישלונות/ניתוחים
חלקיים, ולא חוזים נקיים. זיהוי שגיאות הוא שמרני ויכול להוציא גם ריצות
מועילות; הוא אינו אימות מלא של נכונות הניתוח הסטטי.

המיפוי נעשה לפי `(tool, detector)` בלבד, ורק תאי TRUE בטבלת המיפוי
הגרסאית. Ignore/Other אינם הופכים לחולשה. הוכחת יכולת של גלאי אינה
הוכחה שאותו גלאי היה מופעל בכל הרצה, בפרט כשגרסת הכלי/התצורה חסרה.

ב־331,153 רשומות אין זיהוי build מדויק. ב־47,621 נמצא זיהוי גרסה
בלוג, בעיקר SmartCheck; זיהוי כזה עדיין אינו digest של image או הוכחת
תצורת checks. השדה `per_run_category_support_verified` נשאר false.

קובץ המניפסט מכיל שיעורי התראות תיאוריים בהרצות עם עדות הצלחה, לפי
כלי וקטגוריה, **לפני סינון פרויקטים ומשפחות**. הם מסומנים
`DESCRIPTIVE_PRE_EXCLUSION_AUDIT_ONLY_NOT_A_HINT_DICTIONARY`, אינם נכנסים
לגנרטור ואינם מכונים שכיחות אמיתית. החישוב נעזר ביכולת כלי מוכרת,
ולא בכיסוי מאומת להרצה; לכן גם המכנה התיאורי אינו עובר את תנאי הסף.
אין איחוד של כלים, אין pooling עם DAppSCAN ואין תוצאות ביצועי מודל.

### מקור Ben500

נבדק המקור הציבורי ב־GitLab, פרויקט `programmer-of-nansijie/smart-llama-dpo`,
ברוויזיה `a6ce07e6665e7b4560607808ef5f7ec15ac3948b`.
נשמרו 11 קובצי הערכה, הכוללים 3,542 רשומות. חתימות ה־blob הושוו לעץ
המקור. ה־join משתמש בקוד וטוקנים בלבד; תוויות target אינן משמשות למיפוי,
לבחירה או לכוונון הרמז. טוען JSON קורא את הרשומות בשלמותן אך אינו משתמש
בשדות target ואינו כותב אותם לפלט הביקורת.

כל 500 קובצי Ben500 נמצאו במקור לפי קוד. **לא שוחזרה זהות פרויקט
מוסמכת לאף אחד מהם ולא שוחזר קישור Mainnet.** ב־3,299 רשומות אין source,
וב־243 יש הסמן הגנרי source2. שמות הקבצים והסמן אינם הוכחת פרויקט.
אין להסיק מאפס זהויות ששוחזרו שאין חפיפה. כל מדגם Dev250 כלול ב־Ben500
ונחשב חשוף לפיתוח, ולא holdout חדש.

### סריקת משפחות וקורפוס הסגר

הסריקה משווה טקסט קוד בלבד של 500 Ben500 ועוד 16,670 קובצי המאגר הישן
מול כל 47,398 קובצי SmartBugs Wild. כל מקור Wild נבדק כנגד Git blob
ברוויזיה `91ec17573d3e0f42cc7d4a6d2883b941901c26e5`.

הכלי המקורי `scripts/normalize_solidity_families.cjs` לא שונה. נוספה
מעטפת streaming שמחשבת אותה חתימה בלי להדפיס את כל AST הקנוני.
בדיקת parity מכסה שינוי שם מקומי, ירושה ומקור שלא ניתן לפענח.
alpha-renaming הוא כלי לאיתור מועמדים למשפחה; הוא אינו הוכחת שקילות
סמנטית. ירושה/imports/assembly והצללות שמות מובילים לשימור שמות.
כשל parser מוביל ל־fallback מפורש; כשל משאבים מוביל להסגר.

לריצה הסופית נכתבו חתימות הקוד וה־parser לפני ההתחלה, ונבדק שלא השתנו
בסיום. פלטי שתי הריצות החלקיות נשמרו בנפרד ולא שימשו cache סמוי. בפרט
תיקייה ישנה בשם `family-audit-complete` היא **חלקית**, למרות שמה; רק
`family-audit-final/manifest.json` מעיד על ריצה שהסתיימה.

בדיקת AST זו מכסה את Wild. ל־948 מקורות DAppSCAN לא ניתנה כאן clearance
של AST, והם נשארים בהסגר ממילא בגלל קישור Mainnet וזהות finding חסרים.
אין להסיק ש־AST לא תואם מוכיח הפרדת פרויקטים, תתי־קטעים או dependency
closure. טבלת ההסגר הסופית משמרת סיבות חופפות בנפרד ואינה סוכמת אותן
כאילו היו קבוצות זרות.

## המימוש והחיבור לתשתית

המימוש מופרד תחת `vpd9/`. הגנרטור מקבל source וקונפיגורציה מוקפאת;
רשומות אמת/קטגוריות יעד/שם פרויקט אינן נמסרות למודל. V1 קבוע לכל קוד.

`load_verified` מחייב SHA256 חיצוני, סכמה ומצב מתאימים, סגירת כל השערים,
artifact hashes, איסור aggregate pilot, ושיעורים המתאימים לספירה/מכנה.
נאסרות יחידות מעורבות בתוך מקור. חתימה מוכיחה שלמות bytes ולא אמת מדעית:
אדם שיכתוב ידנית מניפסט כוזב ויחתום אותו לא יקבל בכך ראיה למתודולוגיה.
הבדיקה העצמאית של שרשרת הראיות נותרת חיונית.

נתיב הטוקנייזר וה־mock הקיים נשאר נפרד. אין מתג allow-unverified בנתיב
המודל האמיתי. שינוי status בפיילוט אינו מספיק כדי להעבירו לשם.

`vpd9/experiment.py` ו־`scripts/run_vpd9_experiment.py` מכינים נתיב להפעלה
עתידית בידי המשתמש, ורק למודלים סיבתיים מקומיים. ההכנה בודקת dictionary
לפני גישה לטוקנייזר או ל־weights, ו־allowlist של מזהה/חתימת מקור ההערכה.
הבחירה ב־Dev250 דטרמיניסטית לפי seed; hash מחושב לכל קובץ. תיקון v0.4
משלים חתימה שחסרה תחילה בנתיב ה־CLI. בדיקה מוודאת בחירה זהה לפי seed,
בחירה שונה ל־seed אחר וחתימות מקור תקינות.

הטוקנייזר נטען מתוך cache בלבד, ללא remote code. נדרשת רוויזיה בלתי
משתנה בת 40 תווים. המודל אינו נטען בשלב prepare. נבדקים כל הקוד והרמז
בתבנית הצ׳אט של המודל בפועל: עד 650 טוקנים לרמז ו־4096 כולל 8 לפלט.
אין truncation שקט. verbalizer yes/Yes/no/No חייב לעבור בדיקת single-token.
הציונים הם conditional first-token mass, ולא הסתברויות מכוילות לחולשה.

חמש הזרועות לכל מקור: baseline, neutral בקירוב אורך, categories בלבד,
rates ו־permuted עם seed קבוע. ערבוב שומר את כל רשומת count/denominator/rate
יחד. בקרת categories קצרה יותר, ו־neutral אינו פלצבו מוכח. יש לשמור
ולנתח את הבדלי האורך; אין לטעון שאפקט קבוע הוא בהכרח רק הזזת threshold.

לפני execute נבנים שוב הקלטים ונבדקות חתימות הקוד, הנתונים והקונפיגורציה.
משקולות נטענות offline רק לאחר האימות ובקשת execute מפורשת. fixture מסומן
מוגבל ל־mock; ניסיון להפעילו עם backend אמיתי נדחה לפני יצירת תיקיית run.
אין תמיכת API/קריאות בתשלום, סנכרון, פריסה או resume של ניסוי ישן.

הרצה עתידית תפיק baseline טרי אחד לחוזה, וארבע השוואות זוגיות מולו.
עותקי baseline בפורטל נושאים אותו inference_id ואינם תצפיות עצמאיות.
סדר חמש הזרועות מסתובב לפי אינדקס המקור. המקור נבדק מחדש לפני כל קריאה;
שגיאות הן prediction/score=null. נכתבים journal, קלטים, טוקנים, פלט,
latency, שגיאות ומצבי completed/interrupted. אינטגרציית SQLite נבדקה ב־mock;
תאימות schema אינה הוכחה שהמודל האמיתי ירוץ בהצלחה או שישפר מדדים.

**מגבלה שנותרה במוצר:** הפורטל מכין כיום פקודת preflight טכנית של Qwen
בלבד. אין בו כעת מסלול פעיל לבחירת מודל ולהרצת VPD9 אמיתי. נתיב CLI
השמור אינו תחליף לאישור הנתונים ולבדיקת אינטגרציה עם המודל שהמשתמש יבחר.

## מה דרוש כדי להגיע לניסוי אמיתי לפי הפרוטוקול

1. מיפוי מוסמך מקורות ההערכה לפרויקטים/פריסות, ומידע מספיק על פרויקטי
   הייחוס כדי להוציא פרויקט שלם וקרוביו. חלופה מחקרית היא לבנות cohort
   הערכה חדש שמקורו ידוע, אך זו החלטת תכנון שיש להקפיא ולבדוק, ולא שינוי
   שמוסווה כפתרון טכני לחפיפה.
2. לקורפוס Wild: עדות מספקת לגרסאות ולהפעלת checks בהרצות ההיסטוריות,
   או ניתוח סטטי חדש עם כלים ותצורות נעולים. עצם pin של מאגר התוצאות
   אינו pin של build הכלי. כל run/category לא ידועים נשארים מחוץ למכנה.
3. למסלול DAppSCAN: קשר מקור־פריסת chain 1 וזהות report/finding אמיתית.
   record_id מקומי או שם תיקייה אינם תחליף ל־finding_id.
4. שמירת holdout חדש לפי פרויקט ומשפחה לפני הקפאת המילון; בלי להשתמש
   בתוויותיו לכוונון. לא להכריז על חלק מה־250/500 הקיימים כבלתי חשוף.
5. רק אז: חישוב שיעורים במכנים המתאימים, full-cohort flag fractions
   בנפרד, manifest מתועד וביקורת. במסלול כלי יש לחשב לפי כלי/גרסה/
   קטגוריה. אין הכרח להפעיל את שני מקורות הרמז יחד; השערים צריכים
   להתפרש ולהיות מתועדים לפי המקור שנבחר, כולל אי־תחולה מוצדקת של issue
   identity על נתוני כלי, ולא סימון true סתמי.
6. בדיקת tokenizer מלאה למודל שיבחר המשתמש והרצה חדשה ביוזמתו. לאחר
   הרצה תקפה יש להשלים דוח paired עם valid coverage/intersection,
   positive/macro F1, MCC, recall/FPR, accuracy, fixes/harms, McNemar,
   אי־ודאות/multiplicity, ו־AUROC/AP רק אם הציונים והתוויות מאפשרים.
   cluster bootstrap לפי פרויקט דורש זהות פרויקט אמינה; אין לספק CI
   מופרך מתוך השדה הגנרי שקיים כיום. לא חושבו כאן מדדי מודל או מובהקות.

פיילוט על מודל אמיתי תחת הנחות חלשות יותר דורש החלטה מפורשת לשנות את
הפרוטוקול. לא נוסף קוד שמאפשר שינוי כזה אוטומטית, ולא התקבל אישור לכך.

## חלופה קונקרטית לביקורת — לא אושרה ולא הופעלה

אם אי אפשר להשיג מיפוי פרויקטים ותצורות היסטוריות, אפשר לשקול פרוטוקול
אחר של **פיילוט פיתוח חקרני בלבד**: מקור Wild בלבד, פלטים עם עדות הצלחה
לפי כלי, הסרת חפיפות שנצפו בבייטים/טוקנים/AST והצגת כיסוי חסר במפורש.
המספרים ייקראו תדירויות התראות נצפות בקורפוס ההיסטורי; אין להציגם
כשיעורים במכנה של בדיקות נתמכות מאומתות כאשר תצורת checks חסרה.
אין לשלב DAppSCAN שאינו עומד בדרישות זהות ממצא ופריסה. מדגם הפיתוח
הקיים יהיה חשוף במוצהר, ללא טענת holdout או עצמאות פרויקטים. אפשר יהיה
לבחון רגישות של תוצאות הסרת החפיפות, לצד חמש בקרות קפואות, ולדווח על
coverage ושינויי הכרעה בלי טענת הכללה או שכיחות אמיתית.

זו אינה השלמה של הפרוטוקול הנוכחי. נדרש אישור מפורש לשינוי הדרישות,
הגדרת סטטוס ניסויי נפרד, ביקורת על המכנים והטיות הבחירה, והוספת נתיב
שלא ניתן לבלבל עם `verified_eth_corpus`. כרגע לא נכתב bypass כזה, לא
נוצר מילון כזה והפורטל אינו מאפשר ניסוי מודל. על ChatGPT להכריע האם
פיילוט כזה מועיל ומוצדק, או שיש להחליף/להשלים את מקורות הנתונים תחילה.

## שאלות לביקורת ChatGPT

- האם פירוש ה־schemas וכללי ההצלחה מחמירים מספיק? האם יש false success
  או כשלי לוג שאינם מכוסים? אין להסתפק בספירת null/empty arrays.
- האם מיפוי detector לפי tool מונע צירוף שגוי? האם מיפוי יכולות מוצג
  בטעות ככיסוי אמיתי? בדוק בנפרד את המכנה התיאורי והמדעי.
- האם ה־joins, ה־Git trees וה־hashes ניתנים לשחזור? האם אומת המקור
  המלא או עץ API מקוטע בלבד? הבחנה זו שונה בכל מקור.
- האם מופיעות טענות חזקות מדי על משפחות, mainnet, אי־חפיפה או holdout?
- האם יש נתיב מהפיילוט או מ־fixture לטעינת weights? האם labels/meta
  יכולים להגיע ל־prompt? האם תקלות משנות score/prediction ל־null?
- האם כיסוי AST/קוד חלקי מוצג כהפרדה מלאה? האם הסגר נועד למנוע גם
  מקור לא ידוע ולא רק התאמות שנצפו?
- האם הבקרות והאורכים מספיקים למחקר? האם הניסוי העתידי יספק מכנה
  זוגי תקף ולא יתייחס לבסיס מועתק כאל עוד חיזוי עצמאי?
- האם יש הבדל בין מוכנות הנדסית, כשירות מדעית ומדידת תועלת בפועל?
  יש לדחות טענת שיפור או חדשנות בהיעדר ניסוי תקף.

## פקודות שחזור מקומיות

כל תיקיית output חייבת להיות חדשה. אין לדרוס את הראיות הקיימות.

```sh
cd /Users/lalush/PycharmProjects/hintlab-shared
.venv-models/bin/python -m unittest discover -s tests -v
python3 scripts/ingest_vpd9_raw_results.py --help
python3 scripts/audit_vpd9_evaluation_provenance.py --help
python3 scripts/audit_vpd9_families.py --help
python3 scripts/finalize_vpd9_audit.py --help
.venv-models/bin/python scripts/run_vpd9.py --mode preflight --allow-pilot-technical --dictionary knowledge/vpd9/pilot/vulnerability_priors.json --num-contracts 250 --output .hintlab/vpd9-review-preflight-NEW
```

אין להריץ `run_vpd9_experiment.py --execute` כעת: אין מילון שעבר את השערים.
הפורטל המקומי מציג DEMO בלבד ב־`http://127.0.0.1:8789/vpd9.html`.
לא בוצעו push, sync לשרת משותף או deployment. שינוי נכסי הפורטל המקומיים
אינו מעדכן את אתר Render או את המחשב של בן.


## תוצאות סופיות של הסריקה והאימות

הסריקה הסופית הסתיימה: 17,170 קובצי הערכה ו־47,398 קובצי Wild, סך הכול
64,568. נמצאו 46,977 חתימות משפחה בייחוס, ו־47 חתימות משותפות להערכה
הכוללות 72 קובצי Wild. 589 קובצי Wild ו־47 קובצי הערכה נותחו ב־token
fallback ולא קיבלו פענוח AST. אין כשל משאבים מסומן בריצה הסופית.
הספירות אינן מוכיחות שהמשפחות שאינן תואמות נפרדות מבחינת פרויקטים.

הארכיון הגולמי מכיל 47,591 כתובות היסטוריות שונות. 193 מהן אינן קיימות
בארכיון המקורות המקומי. לכל 47,398 מקורות Wild יש לפחות רשומת raw run
אחת, אך אין פירוש הדבר ניתוח מוצלח או כיסוי מלא. בכך נסגר פער “ללא
תוצאה” שנצפה בקובץ הסיכום, בלי להפוך כשל או תצורה חסרה לבדיקה נקייה.

טבלת `reference_quarantine.csv` מונה את כל 48,346 מקורות הייחוס, עם
חתימת source, מצב AST, התאמות שנצפו וסיבות הסגר. **מספר מקורות strict
eligible נשאר אפס.** כל ששת תנאי הסף נשארים מפורשים; source lineage
עבר, וחמשת האחרים לא הוסמכו ברמת הפרויקט הכולל. אין לפרש זאת כאחוז
חסר בקוד. יש לבחון אי־תחולה וסגירת שערים בנפרד לכל מקור לפני מילון עתידי.

### בדיקות שבוצעו

- 95 בדיקות הפרויקט עברו בסבב v0.4: `tests-acceptance-v04.log`. נכללות
  בדיקות קוד קיים, שמירת auth של נכסי VPD9 בפורטל המשותף, טעינה חסומה
  של פיילוט, fixtures ומוקי שגיאות, שלמות prompts ו־SQLite ו־AST parity.
- 2,500 קלטים ב־v0.4 נבדקו עם טוקנייזר אמיתי cached, עבור 250 מקורות
  ושני מקורות מידע × חמישה תנאים. כל הסטטוסים preflight_only, ללא
  prediction/score. הקלטים 95–735 טוקנים, עם רזרבה 8. בקרת neutral
  קצרה ב־6–7 טוקנים מהיעד הנמדד. בדיקות אלה הן על הפיילוט הטכני, לא
  על מילון empirical חדש שעבר תנאי סף.
- `finalize_vpd9_audit.py` אומת מול הנתונים המלאים: חתימת הארכיון, פלטי
  הגולמי, join המקורות, fingerprints, שלמות מפת AST, ספירת סטטוסים,
  כפילות מפתחות והשוואת source hashes מול corpus v0.3. הסקריפט אינו
  מייצר verified dictionary או נותן clearance לפרויקט.
- בדיקות תחביר Python/Node עברו. מסד DEMO המקומי משמש להצגה בלבד.
- לא נטענו weights של מודל הכרעה; אין real inference, אין paid API,
  אין sync לשרת החי, אין push ואין deployment.

בדיקת השימור אימתה 17,272 קבצים מול תחילת VPD9: ארבעת קובצי חיבור
הפורטל בלבד השתנו מבין הקבצים שהיו אז קיימים; 17,268 זהים ואין חסרים.
אין להסיק מכך אימות hash היסטורי למסדי נתונים, שהצילום הראשוני לא כלל.
לא נפתחו מסדי ניסויי מודל ישנים לצורך חידוש הרצה. תיקיות VPD9 החדשות
והקוד שנוסף אינן נחשבות “קובץ קיים שהשתנה” בצילום הראשוני.

### מצב בסיום המסירה

סריקת AST ותהליכי הילדים שלה הסתיימו. הפורטל המקומי על 8789 נשאר פתוח
ומציג מצב חסום/DEMO; הוא אינו תהליך model inference. אין תהליך אימון
או ניסוי מודל חדש ברקע מטעם העבודה הזו. נקודת העצירה הזמנית הקודמת
נשמרת כתיעוד היסטורי; אין להעדיף את סטטוס paused הישן על מסמך זה.

הערכות הזמן בשיחה התייחסו לסריקה ולתיעוד, לא למועד זמינות ניסוי מודל.
כעת אין ETA מבוסס להשלמת הפרטים שלא פורסמו. בקשת המשתמש הנוכחית היא
להעביר את ההכרעה לצ׳אט מבקר, ולכן אין להמשיך לשנות פרוטוקול או להפעיל
מודל אוטומטית לאחר יצירת מסמך זה.

## מניפסטים וראיות לעיון עצמאי

הקובץ הנוכחי כולל את המניפסטים ואת קוד המימוש העדכני להלן. הארכיונים,
הטבלאות המלאות והיומנים הגדולים נשארים מקומית. צ׳אט שמקבל רק MD יכול
לבקר את הקוד והסיכומים, אבל אינו רשאי לטעון שפתח ושחזר את מאות אלפי
הרשומות עצמן בלי שקיבל את הקבצים או גישה לסביבת העבודה.

קובצי הבדיקה המקומיים תחת
`.hintlab/vpd9-continuation-20261205/` כוללים raw-runs-complete,
evaluation-provenance, family-audit-final, readiness-v04 ו־dev250-preflight-v04.


### מוכנות והסגר

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/readiness-v04/readiness.json`

```json
{
  "version": "vpd9-0.4.0",
  "portal_id": 10,
  "scientific_status": "blocked_scientific_gates",
  "actual_model_calls": 0,
  "remote_sync_calls": 0,
  "deployed": false,
  "reference_sources": 48346,
  "wild_sources": 47398,
  "strict_eligible_sources": 0,
  "raw_run_rows_all_datasets": 378774,
  "raw_statuses_by_dataset_tool": {
    "curated:honeybadger:unknown": 59,
    "curated:honeybadger:failed_or_incomplete": 10,
    "icse20:honeybadger:unknown": 9608,
    "icse20:honeybadger:failed_or_incomplete": 11250,
    "curated:maian:failed_or_incomplete": 4,
    "curated:maian:unknown": 65,
    "icse20:maian:failed_or_incomplete": 9210,
    "icse20:maian:unknown": 4327,
    "curated:manticore:unknown": 36,
    "curated:manticore:failed_or_incomplete": 1,
    "icse20:manticore:unknown": 9492,
    "icse20:manticore:failed_or_incomplete": 1343,
    "curated:mythril:success": 65,
    "curated:mythril:failed_or_incomplete": 3,
    "curated:mythril:unknown": 1,
    "icse20:mythril:success": 41559,
    "icse20:mythril:failed_or_incomplete": 5756,
    "icse20:mythril:unknown": 244,
    "curated:osiris:failed_or_incomplete": 40,
    "curated:osiris:success": 29,
    "icse20:osiris:failed_or_incomplete": 40421,
    "icse20:osiris:success": 6855,
    "icse20:osiris:unknown": 242,
    "curated:oyente:success": 67,
    "curated:oyente:failed_or_incomplete": 2,
    "icse20:oyente:success": 40332,
    "icse20:oyente:failed_or_incomplete": 7165,
    "icse20:oyente:unknown": 58,
    "curated:securify:unknown": 69,
    "icse20:securify:unknown": 47113,
    "icse20:securify:failed_or_incomplete": 436,
    "icse20:securify:invalid_json": 8,
    "curated:slither:success": 67,
    "curated:slither:unknown": 2,
    "icse20:slither:success": 40745,
    "icse20:slither:unknown": 6767,
    "icse20:slither:failed_or_incomplete": 45,
    "curated:smartcheck:unknown": 69,
    "icse20:smartcheck:unknown": 47528,
    "icse20:smartcheck:failed_or_incomplete": 29,
    "curated:solhint:unknown": 69,
    "icse20:solhint:unknown": 47583
  },
  "raw_build_evidence": {
    "unknown_exact_build;raw_snapshot_pinned": 331153,
    "identified_in_log": 47621
  },
  "raw_wild_addresses": 47591,
  "raw_wild_addresses_without_source": 193,
  "wild_sources_without_raw_run": 0,
  "ast_evaluation_sources": 17170,
  "ast_reference_sources": 47398,
  "ast_modes": {
    "evaluation:token_identity_fallback": 47,
    "evaluation:ast_alpha_candidate": 4199,
    "evaluation:ast_identity": 12924,
    "reference:ast_identity": 36918,
    "reference:ast_alpha_candidate": 9891,
    "reference:token_identity_fallback": 589
  },
  "observed_ast_matching_wild_sources": 72,
  "ast_reference_families": 46977,
  "ben500_upstream_code_matches": 500,
  "ben500_recovered_project_ids": 0,
  "quarantine_reasons_nonexclusive": {
    "evaluation_project_identity_unknown": 48346,
    "new_holdout_not_reserved": 48346,
    "source_to_mainnet_linkage_unverified": 948,
    "unique_report_issue_identity_unverified": 948,
    "not_in_wild_ast_screen": 948,
    "observed_evaluation_raw_overlap": 947,
    "observed_evaluation_token_overlap": 1016,
    "historical_tool_build_and_enabled_category_coverage_unverified": 47398,
    "ast_structure_unresolved": 589,
    "observed_evaluation_ast_family_overlap": 72
  },
  "gates": {
    "source_lineage": true,
    "mainnet_source_linkage": false,
    "issue_identity": false,
    "tool_success_coverage": false,
    "evaluation_project_family_exclusion": false,
    "holdout_reserved": false
  },
  "limitations": [
    "No verified reference dictionary and no real model predictions exist.",
    "Raw success heuristics and capability mappings do not prove per-run category coverage.",
    "AST screen covers Wild; DAppSCAN remains entirely quarantined without AST clearance.",
    "Observed family matches warrant exclusion; unmatched sources do not prove project independence.",
    "All existing 250/500 development sources are exposed; no blind holdout was reserved.",
    "Counts from raw-run diagnostics are pre-exclusion, not usable hint rates."
  ],
  "artifacts": {
    "reference_quarantine.csv": "7219a642c94be7be2c514829ac1ca02c0cfab1d02685254ab4a5263294c5e74a"
  },
  "inputs": {
    "/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-development-20261205/frozen-row-level-v03/reference_contracts.csv": "ea82073d7254e4004629cbfa5d547fea5a05290925e65d16c0b99d5dcc61b1cf",
    "/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/raw-runs-complete/manifest.json": "47fad07c8d2bd4dbab922c4b8324f01262a3e42104c7d3262668aa7ae69c876f",
    "/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/evaluation-provenance/manifest.json": "02581e96b858ad8bb16f04fe517b8fe0729b9de701a423ff7946c67b99568d2f",
    "/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/family-audit-final/manifest.json": "ba03904a40f298aaf0d88ed780ed1602741acfcea93043e0c4ddd5b8fba8653f"
  },
  "script_sha256": "29f4bf774b6b064790f360251d78a5f7abc77df47ba70084c4bcff5582aee690"
}
```

### תוצאות גולמיות

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/raw-runs-complete/manifest.json`

```json
{
  "schema": "vpd9-raw-run-audit-v1",
  "source_revision": "f7b1728df62740f7e043f8f86645ad3a60465793",
  "archive_sha256": "4f8be517e43629becb4227a50523ef6afdb6bae379ce0b7831a9d37dbbd0746b",
  "git_tree_sha1": "d8b2c17b5fbbfc881664c846e1beec270d11bbf2",
  "archive_git_tree_verified": true,
  "mapping_sha256": "394a8ddf28ca0e031f79fbadd30196b833d5d6a143bf4084694e921ef3bd87e8",
  "mapping_policy": "tool-specific TRUE capability mappings only; Ignore/Other excluded; per-run enabled detector configuration remains unknown",
  "run_rows": 378774,
  "statuses": {
    "honeybadger:failed_or_incomplete": 11260,
    "honeybadger:unknown": 9667,
    "maian:failed_or_incomplete": 9214,
    "maian:unknown": 4392,
    "manticore:failed_or_incomplete": 1344,
    "manticore:unknown": 9528,
    "mythril:failed_or_incomplete": 5759,
    "mythril:success": 41624,
    "mythril:unknown": 245,
    "osiris:failed_or_incomplete": 40461,
    "osiris:success": 6884,
    "osiris:unknown": 242,
    "oyente:failed_or_incomplete": 7167,
    "oyente:success": 40399,
    "oyente:unknown": 58,
    "securify:failed_or_incomplete": 436,
    "securify:invalid_json": 8,
    "securify:unknown": 47182,
    "slither:failed_or_incomplete": 45,
    "slither:success": 40812,
    "slither:unknown": 6769,
    "smartcheck:failed_or_incomplete": 29,
    "smartcheck:unknown": 47597,
    "solhint:unknown": 47652
  },
  "rates_scope": "DESCRIPTIVE_PRE_EXCLUSION_AUDIT_ONLY_NOT_A_HINT_DICTIONARY",
  "descriptive_successful_run_rates": [
    {
      "tool": "mythril",
      "category": "access_control",
      "count": 1075,
      "denominator": 41559,
      "rate": 0.025866839914338653
    },
    {
      "tool": "mythril",
      "category": "arithmetic",
      "count": 18552,
      "denominator": 41559,
      "rate": 0.4464015014798239
    },
    {
      "tool": "mythril",
      "category": "front_running",
      "count": 2019,
      "denominator": 41559,
      "rate": 0.04858153468562766
    },
    {
      "tool": "mythril",
      "category": "reentrancy",
      "count": 8474,
      "denominator": 41559,
      "rate": 0.20390288505498208
    },
    {
      "tool": "mythril",
      "category": "unchecked_low_calls",
      "count": 444,
      "denominator": 41559,
      "rate": 0.010683606439038476
    },
    {
      "tool": "osiris",
      "category": "arithmetic",
      "count": 1378,
      "denominator": 6855,
      "rate": 0.2010211524434719
    },
    {
      "tool": "osiris",
      "category": "denial_service",
      "count": 78,
      "denominator": 6855,
      "rate": 0.011378555798687089
    },
    {
      "tool": "osiris",
      "category": "reentrancy",
      "count": 142,
      "denominator": 6855,
      "rate": 0.020714806710430342
    },
    {
      "tool": "osiris",
      "category": "time_manipulation",
      "count": 431,
      "denominator": 6855,
      "rate": 0.06287381473377097
    },
    {
      "tool": "oyente",
      "category": "access_control",
      "count": 2,
      "denominator": 40332,
      "rate": 4.9588416145988295e-05
    },
    {
      "tool": "oyente",
      "category": "arithmetic",
      "count": 34206,
      "denominator": 40332,
      "rate": 0.8481106813448378
    },
    {
      "tool": "oyente",
      "category": "denial_service",
      "count": 874,
      "denominator": 40332,
      "rate": 0.021670137855796887
    },
    {
      "tool": "oyente",
      "category": "reentrancy",
      "count": 308,
      "denominator": 40332,
      "rate": 0.007636616086482198
    },
    {
      "tool": "oyente",
      "category": "time_manipulation",
      "count": 1448,
      "denominator": 40332,
      "rate": 0.03590201328969553
    },
    {
      "tool": "slither",
      "category": "access_control",
      "count": 2349,
      "denominator": 40745,
      "rate": 0.05765124555160142
    },
    {
      "tool": "slither",
      "category": "denial_service",
      "count": 2552,
      "denominator": 40745,
      "rate": 0.06263345195729537
    },
    {
      "tool": "slither",
      "category": "reentrancy",
      "count": 8766,
      "denominator": 40745,
      "rate": 0.21514296232666585
    },
    {
      "tool": "slither",
      "category": "time_manipulation",
      "count": 1984,
      "denominator": 40745,
      "rate": 0.048693091176831516
    },
    {
      "tool": "slither",
      "category": "unchecked_low_calls",
      "count": 12207,
      "denominator": 40745,
      "rate": 0.299595042336483
    }
  ],
  "per_run_category_support_verified": false,
  "scientific_status": "blocked_pending_project_family_exclusion_and_holdout",
  "limitations": [
    "Exact builds absent from most raw outputs remain unknown; snapshot identity is not an image digest.",
    "Detector capability mappings do not prove the exact checks enabled in each historical run.",
    "Completion heuristics are tool-specific conservative evidence, not exhaustive static-analysis coverage.",
    "No rates from these pre-exclusion rows may enter a scientific hint.",
    "Curated runs retained for schema audit only; no synthetic source enters the reference cohort."
  ],
  "raw_runs_sha256": "ec5d3689f06e7008d5c90d12a81cdc9db7ab1446db7d5a837f570c0ed71169f6",
  "parser_sha256": "abfb67a99380a48a05768a2d7297f738a3cd61f769bf370dfa5109355d6f006c"
}
```

### מקור חוזי ההערכה

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/evaluation-provenance/manifest.json`

```json
{
  "version": "vpd9-evaluation-provenance-v1",
  "upstream_revision": "a6ce07e6665e7b4560607808ef5f7ec15ac3948b",
  "upstream_url": "https://gitlab.com/programmer-of-nansijie/smart-llama-dpo/-/tree/a6ce07e6665e7b4560607808ef5f7ec15ac3948b",
  "upstream_rows": 3542,
  "evaluation_file_count": 11,
  "target_fields_ignored": true,
  "schemas": {
    "contract,file_name,target": 3299,
    "contract,file_name,source,target": 243
  },
  "source_markers": {
    "None": 3299,
    "source2": 243
  },
  "ben500_rows": 500,
  "ben500_rows_with_upstream_code_match": 500,
  "ben500_rows_with_recovered_project": 0,
  "ben500_rows_with_mainnet_source_linkage": 0,
  "project_exclusion_gate": false,
  "reason": "Published evaluation rows identify generic source markers and filenames, not authoritative project/deployment identities.",
  "raw_files": {
    "eval_AV.jsonl": "c55338cb0b80eb41ea36dedbd24eea7d5b85b7b3ada8d898f8df68bf3adc0f58",
    "eval_CI.jsonl": "2d32046598b0f84daf0d0bb727fe2846b38123c96d388565c24e09082fe4dc2f",
    "eval_EA.jsonl": "2d93e9aaa27bc5f7ee3a776c34fa6bec7abfecaf2b057c9aebb9d38f56b7e489",
    "eval_IS.jsonl": "dfe9602c9d1f85846ad4656e1d85e67c106e72cde090e27fca419e5021874a8a",
    "eval_IU.jsonl": "751f8925d70ce38d407f8d358f4a9974c049598b402018e29b130cdc973b1b3a",
    "eval_PE.jsonl": "7235e96f234a791e2955bb77a5bcb13a4a861bc48ab9db0364594707cf19f670",
    "eval_PO.jsonl": "497fd570d8c55d2a351fb7bc4bd97b4d769aafd0cc8529f96709fa2c85f13670",
    "eval_delegatecall.jsonl": "5f1bd75c560b1e03375ad34c488a10a530ad73ac694d428ceb21cf631133b644",
    "eval_integeroverflow.jsonl": "5c1e5513715140ecdf67a506f4a550ff9b2d3c80463f9b8fba5044e5fec3faaf",
    "eval_reentrancy.jsonl": "8db0921dc3a90c8e667e2656e6ec341747e02be41032d526d84687fb1d0b9a14",
    "eval_timestamp.jsonl": "a07de16f957ca76d8416d5e7f06c2d0470faa1d9db640ad5ec04e9ea11507b64"
  },
  "joins_sha256": "8d52548064c38ef5aad9827c32952e4afce9c5ce2afc90e93984bff87484e75c",
  "script_sha256": "a756def6b4de529ebd05918fd479b618346928a7d544995755e84b09b17a94e1"
}
```

### סריקת AST

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/family-audit-final/manifest.json`

```json
{
  "version": "vpd9-ast-screen-v1",
  "labels_read": false,
  "evaluation_sources": 17170,
  "reference_sources": 47398,
  "reference_families": 46977,
  "overlapping_families": 47,
  "modes": {
    "evaluation:token_identity_fallback": 47,
    "evaluation:ast_alpha_candidate": 4199,
    "evaluation:ast_identity": 12924,
    "reference:ast_identity": 36918,
    "reference:ast_alpha_candidate": 9891,
    "reference:token_identity_fallback": 589
  },
  "project_exclusion_status": "unresolved_evaluation_and_wild_project_identity",
  "limitations": [
    "AST shapes are conservative candidate groupings, not semantic equivalence.",
    "Parse fallback retains identifiers; source fragments and project closure remain unresolved.",
    "Completed AST pass is not by itself permission to pass the project exclusion gate."
  ],
  "fingerprints": {
    "scripts/normalize_solidity_families.cjs": "3656898647293dfc3c7e6207a26d2449e2227330805baf720f727086ea14264b",
    "scripts/vpd9_family_stream.cjs": "70823aaa661a966bd3a57e08dfdc0d59054f446bd5491d2c4c5f8a24397e797e",
    "scripts/audit_vpd9_families.py": "40a02e51bc0969d64c9e9c1baee5b83b85c1449244176ded473f68bd00f4a097",
    "tools/solidity-parser/package-lock.json": "6149bb7abdcb9296863021f1e807c564a88c22f46bda5582e9852f8bb8387916"
  },
  "inventory_sha256": "5e16eb82ccf41bf78d0a03255f4e2a6946189d140245f5491b2b183d9dd5cb9e",
  "excluded_reference_id_count": 72,
  "excluded_ids_location": "family-audit-final/manifest.json and readiness-v04/reference_quarantine.csv"
}
```

### בדיקת קלטים

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/preflight-validation.json`

```json
{
  "prompts": 2500,
  "statuses": {
    "preflight_only": 2500
  },
  "full_prompt_tokens_min": 95,
  "full_prompt_tokens_max": 735,
  "neutral_residual_tokens_min": -7,
  "neutral_residual_tokens_max": -6,
  "generation_reserve": 8,
  "actual_model_calls": 0,
  "journal_sha256": "8c8585e62698ddac0d3cb55afff2c70177922624153c88dbeb95de476b77fed0",
  "all_prompt_budgets_and_null_predictions_verified": true
}
```

### שימור קבצים

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/preservation-final.json`

```json
{
  "preexisting_files_hashed": 17272,
  "changed_preexisting_files": [
    "portal.py",
    "shared_portal.py",
    "portal_assets/shared.js",
    "portal_assets/app.js"
  ],
  "missing_preexisting_files": [],
  "unchanged_preexisting_files": 17268,
  "changes_since_v03_checkpoint": [
    "vpd9/__init__.py",
    "vpd9/core.py",
    "tests/test_vpd9.py",
    "portal_assets/vpd9-summary.json",
    "portal_assets/vpd9.html"
  ],
  "historical_database_hash_comparison": "unavailable_initial_snapshot_excluded_dot_hintlab",
  "historical_model_experiments_resumed": false
}
```

### חתימות הקוד

מקור מקומי: `/Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-continuation-20261205/code-manifest.json`

```json
{
  "vpd9/__init__.py": "71e8c812049503238d874613a0b4a38faae828d078274e8220dd94cdd8929117",
  "vpd9/core.py": "dceedbd322f85a519c7f019860fa4829ce6d2bd7050459f0f2242de927a873da",
  "vpd9/corpus.py": "cadffebf98faed26f55d81b6821409ae0d73dddfb446197342bf73cbae7508ca",
  "vpd9/study.py": "0885d18ae63d3dbbd45d6be0b488a6ceec36078de6a84e5ff197d117d0f098cc",
  "vpd9/experiment.py": "dd8b757e25c3eb5eb7df969af2f89a84c282c409a45f3708a19c09aabb0b24e3",
  "vpd9/raw_smartbugs.py": "abfb67a99380a48a05768a2d7297f738a3cd61f769bf370dfa5109355d6f006c",
  "scripts/run_vpd9_experiment.py": "e0a491b00048db9b70a87697b5a3bd90df1c8a72ac0dd8c41b8079fd9fe61f03",
  "scripts/ingest_vpd9_raw_results.py": "44844aefe45c903849f782480e26acb333f78dce5da52e2b4a28ad0f4aff5829",
  "scripts/audit_vpd9_evaluation_provenance.py": "a756def6b4de529ebd05918fd479b618346928a7d544995755e84b09b17a94e1",
  "scripts/audit_vpd9_families.py": "40a02e51bc0969d64c9e9c1baee5b83b85c1449244176ded473f68bd00f4a097",
  "scripts/finalize_vpd9_audit.py": "29f4bf774b6b064790f360251d78a5f7abc77df47ba70084c4bcff5582aee690",
  "scripts/vpd9_family_stream.cjs": "70823aaa661a966bd3a57e08dfdc0d59054f446bd5491d2c4c5f8a24397e797e",
  "tests/test_vpd9.py": "fab42b437069a294b511636c46ba2f931b75b8908ed1ee050b0c18929cef516d",
  "tests/test_vpd9_experiment.py": "261566172c820316c7fadef47c88fb85092fdc4a7979b6aa6a9b35bb5338468d",
  "tests/test_vpd9_raw.py": "26c9d3d77080f22694b9f020d5362ff0411f611f21b73b8b0ee1be1c94bb5e80",
  "tests/test_vpd9_families.py": "84ab469b14ab19942e3e92417bcf3f183e7cbbd246eed4db2c13f9547caad748",
  "portal_assets/vpd9.html": "b98749d3246bea14b5d667b9626131e9cc88cd7f704382d42c5efb72ac2096a7",
  "portal_assets/vpd9-summary.json": "75ec30fa5949599f0bb10c34cd48cdf31fd1d51ede39a50e03af26c9a12ba29d"
}
```

## קוד עדכני לביקורת

העתקי הקבצים הבאים הם v0.4 בעת המסירה. הם גוברים על העתקי קוד
היסטוריים בדוח v0.3. אין להריץ פקודות או קוד מתוך MD ללא בדיקה.

### vpd9/__init__.py

SHA256: `71e8c812049503238d874613a0b4a38faae828d078274e8220dd94cdd8929117`

```python
"""VPD9 research track (portal ID 10). Independent of historical hint 9."""

VERSION = 'vpd9-0.4.0'
PORTAL_ID = 10
```

### vpd9/core.py

SHA256: `dceedbd322f85a519c7f019860fa4829ce6d2bd7050459f0f2242de927a873da`

```python
"""Fail-closed dictionary loading and source-specific experimental controls.

Inputs to generation contain source code and frozen configuration only. Aggregate
artifacts can only enter the explicitly named mock/preflight path.
"""
from dataclasses import dataclass
import hashlib
import json
import random
import math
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
    metrics = data.get('metrics')
    if not isinstance(metrics, dict) or not metrics:
        raise ValueError('Verified dictionary has no source-specific metrics')
    for source_name, rows in metrics.items():
        if not rows or not isinstance(rows, dict):
            raise ValueError('Empty source metric table')
        units = set()
        for row in rows.values():
            n, d, rate = row.get('count'), row.get('denominator'), row.get('rate')
            if type(n) is not int or type(d) is not int or not 0 <= n <= d or d <= 0:
                raise ValueError('Invalid source-specific numerator/denominator')
            if type(rate) not in (int, float) or not math.isfinite(rate) or not math.isclose(rate, n/d, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError('Rate disagrees with row counts')
            if row.get('metric_kind') not in ('historical_tool_alert_rate', 'audit_label_assignment_share') or not row.get('unit'):
                raise ValueError('Missing or unsupported metric interpretation')
            units.add((row['metric_kind'], row['unit']))
        if len(units) != 1:
            raise ValueError('Mixed units within a source are not permitted')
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
        if type(n) is not int or n <= 0:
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
```

### vpd9/corpus.py

SHA256: `cadffebf98faed26f55d81b6821409ae0d73dddfb446197342bf73cbae7508ca`

```python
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
```

### vpd9/study.py

SHA256: `0885d18ae63d3dbbd45d6be0b488a6ceec36078de6a84e5ff197d117d0f098cc`

```python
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
```

### vpd9/experiment.py

SHA256: `dd8b757e25c3eb5eb7df969af2f89a84c282c409a45f3708a19c09aabb0b24e3`

```python
"""Guarded paired experiments on a user-selected local model.

Nothing loads model weights at import or preparation time. The corpus gate runs
before any tokenizer/model factory. Aggregate and diagnostic dictionaries cannot
be used here, including through an explicit --execute request.
"""
from dataclasses import replace
import json
import os
from pathlib import Path
import re
import random
import time
import uuid

from . import PORTAL_ID, VERSION
from .core import CONDITIONS, FrozenConfig, canonical, load_verified, render, sha
from .study import preflight

ROOT = Path(__file__).resolve().parents[1]
LOCAL_MODELS = (2, 5, 6, 7, 8, 9)
FINGERPRINT_FILES = ('vpd9/core.py', 'vpd9/experiment.py', 'vpd9/study.py',
                     'hf_diagnostics.py', 'model_handler.py', 'experiment_runner.py',
                     'scripts/run_vpd9_experiment.py')


def fingerprints():
    return {name: sha((ROOT/name).read_bytes()) for name in FINGERPRINT_FILES}


def development_records(count, seed):
    """Source-independent deterministic selection; labels never guide sampling."""
    if type(count) is not int or not 1 <= count <= 250:
        raise ValueError('Use 1..250 exposed development records')
    import experiment_runner as er
    records, audit = er.load_dataset(ROOT/'datasets/dev250/dataset.csv', ROOT/'datasets/ben500/contracts')
    if len(records) != 250 or audit['skipped']:
        raise ValueError('Development cohort changed or has missing sources')
    records = random.Random(seed).sample(sorted(records, key=lambda r: r['contract_id']), count)
    for record in records:
        record['source_sha256'] = sha(Path(record['path']).read_bytes())
    return records


def cached_tokenizer(model_id, revision):
    import model_handler
    if model_id not in LOCAL_MODELS or model_handler.MODEL_REGISTRY[model_id]['backend'] != 'hf_causal_lm':
        raise ValueError('VPD9 experiments support local causal models only; no API backend')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('An immutable 40-character model revision is required')
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer
    repo = model_handler.MODEL_REGISTRY[model_id]['model_id']
    snapshot = snapshot_download(repo_id=repo, revision=revision, local_files_only=True)
    tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    return tok, {'id': model_id, 'repo': repo, 'revision': revision, 'snapshot': str(snapshot),
                 'name': model_handler.MODEL_REGISTRY[model_id]['name']}


def prepare(records, config, model_id, revision, *, tokenizer_factory=None):
    data = load_verified(config)  # Must precede every external/factory call.
    if model_id not in LOCAL_MODELS:
        raise ValueError('No API models supported')
    allowlist = data.get('evaluation_allowlist', {})
    if not records:
        raise ValueError('Empty evaluation cohort')
    if len({r['contract_id'] for r in records}) != len(records):
        raise ValueError('Duplicate evaluation source')
    for record in records:
        if allowlist.get(record['contract_id']) != record['source_sha256']:
            raise ValueError('Dictionary was not screened for this evaluation source/cohort')
        if sha(Path(record['path']).read_bytes()) != record['source_sha256']:
            raise ValueError('Evaluation source changed')
    tok, model = (tokenizer_factory or cached_tokenizer)(model_id, revision)
    import hf_diagnostics
    ids = hf_diagnostics.verbalizer_ids(tok)
    count = lambda text: len(tok(text, add_special_tokens=False, truncation=False)['input_ids'])
    prepared = []
    for record in records:
        source = Path(record['path']).read_text()
        arms = {}
        for condition in CONDITIONS:
            bundle = render(source, data, replace(config, condition=condition), count)
            prompt = preflight(tok, source, bundle['metadata'])
            arms[condition] = {'bundle': bundle, 'prompt': prompt}
        prepared.append({'contract_id': record['contract_id'], 'arms': arms})
    return {'schema': 'vpd9-paired-prepared-v1', 'version': VERSION, 'source': config.source,
        'scientific_status': data['status'], 'dictionary_config': {
            'dictionary_path': config.dictionary_path, 'dictionary_sha256': config.dictionary_sha256,
            'source': config.source, 'seed': config.seed, 'max_hint_tokens': config.max_hint_tokens,
            'selected_categories': list(config.selected_categories)},
        'model': model, 'records': records, 'prepared': prepared,
        'fixture_only': data.get('fixture_only') is True,
        'conditions': list(CONDITIONS), 'verbalizer_token_ids': ids,
        'generation': {'do_sample': False, 'repetition_penalty': 1.0, 'max_new_tokens': 8},
        'fingerprints': fingerprints(), 'model_calls_during_preparation': 0,
        'cohort_status': 'exposed_development_not_blind_holdout',
        'arm_order': 'rotate five frozen conditions by source index',
        'baseline_reuse': 'One fresh inference per source, shared across four paired comparisons'}


def local_backend(model):
    """Only called after every scientific and complete-prompt gate succeeds."""
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from hf_diagnostics import predict_diagnostic
    snapshot = model['snapshot']
    tok = AutoTokenizer.from_pretrained(snapshot, local_files_only=True, trust_remote_code=False)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    device = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    kwargs = {'local_files_only': True, 'trust_remote_code': False,
              'dtype': torch.bfloat16 if device != 'cpu' else torch.float32}
    if device != 'cpu':
        kwargs['device_map'] = {'': device}
    weights = AutoModelForCausalLM.from_pretrained(snapshot, **kwargs)
    weights.eval()
    handle = {'backend': 'hf_causal_lm', 'tokenizer': tok, 'model': weights}
    def predict(source, hints):
        return predict_diagnostic(handle, source, 'split_roles', metadata=hints or None, repetition_penalty=1.0)
    return predict


def execute(prepared, output, *, user_requested_execution=False, tokenizer_factory=None, backend_factory=None):
    if user_requested_execution is not True:
        raise ValueError('Weights/inference require explicit user execution')
    if prepared.get('fixture_only') is True and backend_factory is None:
        raise ValueError('Synthetic fixtures are restricted to mock backends')
    config_data = dict(prepared['dictionary_config'])
    config_data['selected_categories'] = tuple(config_data['selected_categories'])
    cfg = FrozenConfig(**config_data)
    # Recompute every frozen prompt before loading weights. This detects altered
    # labels-independent hints, source bytes, roles, dictionaries and code.
    if prepared['fingerprints'] != fingerprints():
        raise ValueError('Preparation code changed; prepare a new experiment')
    checked = prepare(prepared['records'], cfg, prepared['model']['id'], prepared['model']['revision'],
                      tokenizer_factory=tokenizer_factory)
    if checked != prepared:
        raise ValueError('Prepared prompts/configuration changed')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    (output/'prepared.json').write_text(json.dumps(prepared, ensure_ascii=False, indent=2)+'\n')
    import experiment_runner as er
    from portal import rename_experiment
    fixture = backend_factory is not None
    db = output/'results.sqlite3'
    er.init_db(db)
    runs = {}
    for arm in CONDITIONS[1:]:
        eid = ('demo-vpd9-' if fixture else 'exp-')+uuid.uuid4().hex[:12]
        ec = {'demo': fixture, 'split': 'demo' if fixture else 'development', 'metadata_types': [PORTAL_ID],
            'hint_engine': 'vpd9', 'hint_version': VERSION, 'study_arm': arm,
            'vpd9_source': cfg.source, 'num_contracts': len(prepared['records']),
            'records': prepared['records'], 'models': [prepared['model']['id']], 'seed': cfg.seed,
            'conditions': ['without_hint', 'with_hint'], 'prompt_version': 'vpd9-split-roles-rep1-v1',
            'scientific_status': prepared['scientific_status'], 'unit': 'Solidity source file',
            'workflow': {k:v for k,v in prepared.items() if k not in ('records', 'prepared')},
            'baseline_reuse': prepared['baseline_reuse']}
        with er.database(db) as conn:
            conn.execute('INSERT INTO experiments VALUES (?,?,?)', (eid, er.utcnow(), er.json_text(ec)))
        model_name = 'MOCK · offline fixture' if fixture else prepared['model']['name']
        rename_experiment(db, eid, ('DEMO ' if fixture else '')+'VPD9 · '+cfg.source+' · '+arm)
        runs[arm] = {c: er.ensure_run(db, eid, prepared['model']['id'], model_name, c) for c in ec['conditions']}
    journal = output/'inferences.jsonl'
    calls = 0
    terminal = 'completed'
    try:
        for comparison in runs.values():
            for run in comparison.values():
                er.set_run_status(db, run, 'running')
        predict = (backend_factory or local_backend)(prepared['model'])
        for i, (record, entry) in enumerate(zip(prepared['records'], prepared['prepared'])):
            order = list(CONDITIONS)
            offset = i % len(order)
            order = order[offset:]+order[:offset]
            for arm in order:
                bundle = entry['arms'][arm]['bundle']
                started = time.perf_counter()
                row = {**record, 'arm': arm, 'hints': bundle['metadata'], 'hint_audit': bundle['audit'],
                    **entry['arms'][arm]['prompt'], 'prediction': None, 'score': None, 'status': 'error',
                    'inference_id': uuid.uuid4().hex, 'synthetic_mock': fixture, 'hint_ms': 0.0}
                source_bytes = Path(record['path']).read_bytes()
                if sha(source_bytes) != record['source_sha256']:
                    raise ValueError('Source changed during inference; stopping before a model call')
                source = source_bytes.decode('utf-8')
                calls += 1
                try:
                    result = predict(source, bundle['metadata'])
                    if result.get('status', 'ok') == 'ok' and (type(result.get('prediction')) is not int or result['prediction'] not in (0, 1)):
                        raise ValueError('No valid binary model output')
                    if result.get('input_truncated') is True:
                        raise ValueError('Input truncation detected')
                    row.update(result)
                    row['status'] = result.get('status', 'ok')
                    if row['status'] != 'ok':
                        row.update(prediction=None, score=None)
                except Exception as exc:
                    row.update(status='error', prediction=None, score=None, error=str(exc))
                row['inference_ms'] = (time.perf_counter()-started)*1000
                row['pipeline_ms'] = row['wall_ms'] = row['inference_ms']
                with journal.open('a') as stream:
                    stream.write(json.dumps(row, ensure_ascii=False)+'\n')
                    stream.flush()
                for comparison in ([runs[arm]] if arm != 'baseline' else runs.values()):
                    er.save_prediction(db, comparison['without_hint' if arm == 'baseline' else 'with_hint'], row)
    except BaseException:
        terminal = 'interrupted'
        raise
    finally:
        for comparison in runs.values():
            for run in comparison.values():
                er.set_run_status(db, run, terminal)
        (output/'execution.json').write_text(json.dumps({'status': terminal,
            'actual_model_calls': 0 if fixture else calls, 'mock_backend_calls': calls if fixture else 0,
            'remote_sync_calls': 0, 'prepared_sha256': sha((output/'prepared.json').read_bytes())}, indent=2)+'\n')
    return {'database': str(db), 'actual_model_calls': 0 if fixture else calls, 'mock_backend_calls': calls if fixture else 0}
```

### vpd9/raw_smartbugs.py

SHA256: `abfb67a99380a48a05768a2d7297f738a3cd61f769bf370dfa5109355d6f006c`

```python
"""Parse archived raw SmartBugs outputs without executing their tools.

Completion requires positive evidence. Empty parsed output never establishes
successful execution. Tool build versions absent upstream remain unknown.
"""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import tarfile

from .core import canonical, sha

REVISION = 'f7b1728df62740f7e043f8f86645ad3a60465793'
EXPECTED_TREE = 'd8b2c17b5fbbfc881664c846e1beec270d11bbf2'
FATAL = re.compile(r'Traceback \(most recent call last\)|\b(?:timed out|timeout|segmentation fault|out of memory)\b|'
                   r'CRITICAL:|Solidity compilation failed|Compilation failed|Cannot deploy the contract|'
                   r'contracts have NOT been deployed', re.I)


def parse_mapping(raw):
    import io
    mapping = {}
    support = collections.defaultdict(set)
    for row in csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))):
        tool, name = row['Tools'].strip(), row['Vulnerability name'].strip()
        if not tool:
            continue
        cats = [k for k, v in row.items() if v == 'TRUE' and k not in ('Ignore', 'Other')]
        if len(cats) > 1:
            raise ValueError('Multi-mapped detector needs separate explicit treatment')
        if cats:
            key = (tool, name)
            if key in mapping and mapping[key] != cats[0]:
                raise ValueError('Conflicting tool-specific category mapping')
            mapping[key] = cats[0]
            support[tool].add(cats[0])
    return mapping, support


def classify(tool, data, log):
    if data is None:
        return 'invalid_json', 'raw JSON missing or invalid'
    if log is None:
        return 'unknown', 'execution log missing'
    fatal = FATAL.search(log)
    if fatal:
        return 'failed_or_incomplete', fatal.group(0)
    analysis = data.get('analysis')
    if analysis is None:
        return 'unknown', 'analysis is null'
    if tool == 'mythril' and isinstance(analysis, dict):
        if analysis.get('success') is True and analysis.get('error') is None and isinstance(analysis.get('issues'), list):
            return 'success', 'explicit Mythril success=true, error=null and issues list; no failure marker'
        if analysis.get('success') is False or analysis.get('error'):
            return 'failed_or_incomplete', 'explicit Mythril error/success flag'
    if tool == 'slither' and isinstance(analysis, list):
        completion = re.search(r'analyzed\s*\((\d+) contracts?\),\s*(\d+) result\(s\) found', log)
        if completion and int(completion[1]) > 0 and int(completion[2]) == len(analysis):
            return 'success', 'Slither completion marker agrees with parsed detector count'
    if tool in ('oyente', 'osiris') and isinstance(analysis, list) and analysis:
        complete = log.count('Analysis Completed')
        if complete >= len(analysis) and all(isinstance(a, dict) and isinstance(a.get('errors'), list) for a in analysis):
            return 'success', 'per-contract completion markers cover nonempty parsed analysis list'
    return 'unknown', 'no validated explicit completion signal for this tool/schema'


def detector_names(tool, data):
    a = data.get('analysis')
    if a is None:
        return []
    if tool == 'mythril':
        return [x['title'].strip() for x in a.get('issues', []) or []]
    if tool == 'slither':
        return [x['check'].strip() for x in a]
    if tool in ('oyente', 'osiris', 'honeybadger'):
        return [x['message'].strip() for c in a for x in c.get('errors', []) or []]
    if tool == 'smartcheck':
        return [x['name'].strip() for x in a]
    if tool == 'manticore':
        return [x['name'].strip() for c in a for x in c]
    if tool == 'maian':
        return [k for k, v in a.items() if v is True]
    if tool == 'securify':
        return [name for c in a.values() for name, r in c.get('results', {}).items() if r.get('violations')]
    return []


class GitTree:
    """Reconstruct Git's content tree from tar data, including executable modes."""
    def __init__(self):
        self.entries = collections.defaultdict(dict)
        self.entries[''] = {}

    def add(self, path, data, executable=False, symlink=False):
        parts = path.split('/')
        if any(p in ('', '.', '..') for p in parts):
            raise ValueError('Unsafe archive path')
        parent = '/'.join(parts[:-1])
        mode = '120000' if symlink else '100755' if executable else '100644'
        digest = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).digest()
        self.entries[parent][parts[-1]] = (mode, digest)
        for i in range(1, len(parts)):
            self.entries.setdefault('/'.join(parts[:i]), {})

    def digest(self):
        for directory in sorted(list(self.entries), key=lambda p: p.count('/')+bool(p), reverse=True):
            chunks = []
            for name, (mode, digest) in sorted(self.entries[directory].items(), key=lambda x: (x[0]+('/' if x[1][0]=='40000' else '')).encode()):
                chunks.append(mode.encode()+b' '+name.encode()+b'\0'+digest)
            content = b''.join(chunks)
            digest = hashlib.sha1(b'tree '+str(len(content)).encode()+b'\0'+content).digest()
            if directory:
                parent, _, base = directory.rpartition('/')
                self.entries[parent][base] = ('40000', digest)
            else:
                return digest.hex()
        raise ValueError('Empty archive tree')


def ingest(archive, mapping_path, output):
    archive, mapping_path, output = map(Path, (archive, mapping_path, output))
    output.mkdir(parents=True, exist_ok=False)
    mapping_raw = mapping_path.read_bytes()
    mapping, support = parse_mapping(mapping_raw)
    statuses = collections.Counter()
    rate_n = collections.Counter()
    rate_d = collections.Counter()
    parsed = 0
    git = GitTree()
    pending = None
    fields = ['address', 'tool', 'dataset', 'tool_version', 'tool_build_status', 'run_status',
              'status_evidence', 'mapped_capability_categories', 'per_run_category_support', 'alert_categories', 'unmapped_detectors',
              'json_sha256', 'log_sha256', 'raw_directory', 'source_revision', 'duration_seconds']
    with (output/'raw_tool_runs.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        def flush(item):
            nonlocal parsed
            if item is None:
                return
            tool, dataset, address = item['identity']
            raw_json, raw_log = item.get('json'), item.get('log')
            data = None
            try:
                data = json.loads(raw_json) if raw_json else None
                if not isinstance(data, dict) or data.get('contract') != address or data.get('tool') != tool:
                    raise ValueError('Raw run identity disagrees with archive path')
            except (ValueError, TypeError):
                data = None
            log = raw_log.decode(errors='replace') if raw_log is not None else None
            status, evidence = classify(tool, data, log)
            try:
                names = detector_names(tool, data) if data else []
            except (KeyError, TypeError, AttributeError):
                names, status, evidence = [], 'unknown', 'unrecognized detector output schema'
            alerts = sorted({mapping[(tool, n)] for n in names if (tool, n) in mapping})
            unmapped = sorted(set(names)-{n for t, n in mapping if t == tool})
            version = ''
            if tool == 'smartcheck' and log:
                match = re.search(r'smartcheck-([\d.]+)-jar', log)
                version = match[1] if match else ''
            row = dict(address=address, tool=tool, dataset=dataset, tool_version=version,
                tool_build_status='identified_in_log' if version else 'unknown_exact_build;raw_snapshot_pinned',
                run_status=status, status_evidence=evidence, mapped_capability_categories=canonical(sorted(support[tool])),
                per_run_category_support='unknown_run_configuration_not_archived',
                alert_categories=canonical(alerts), unmapped_detectors=canonical(unmapped),
                json_sha256=sha(raw_json) if raw_json else '', log_sha256=sha(raw_log) if raw_log is not None else '',
                raw_directory='results/'+tool+'/'+dataset+'/'+address, source_revision=REVISION,
                duration_seconds=data.get('duration', '') if data else '')
            writer.writerow(row)
            statuses[(tool, status)] += 1
            if status == 'success' and dataset == 'icse20':
                for cat in support[tool]:
                    rate_d[(tool, cat)] += 1
                    rate_n[(tool, cat)] += cat in alerts
            parsed += 1
            if parsed % 10000 == 0:
                print('RAW_RUNS', parsed, flush=True)
        with tarfile.open(archive, 'r:gz') as source:
            for member in source:
                path = member.name.split('/', 1)[-1]
                if not path or member.isdir():
                    continue
                if member.issym():
                    git.add(path, member.linkname.encode(), symlink=True)
                    continue
                if not member.isfile():
                    raise ValueError('Unsupported archive member type')
                data = source.extractfile(member).read()
                git.add(path, data, executable=bool(member.mode & 0o111))
                match = re.fullmatch(r'results/([^/]+)/(icse20|curated)/([^/]+)/result\.(json|log)', path)
                if not match:
                    continue
                tool, dataset, address, kind = match.groups()
                identity = (tool, dataset, address)
                if pending is None or pending['identity'] != identity:
                    flush(pending)
                    pending = {'identity': identity}
                if kind in pending:
                    raise ValueError('Duplicate raw run archive member')
                pending[kind] = data
            flush(pending)
    reconstructed = git.digest()
    if reconstructed != EXPECTED_TREE:
        raise ValueError('Full archive Git tree does not match pinned upstream commit')
    rates = [{'tool': t, 'category': c, 'count': rate_n[(t, c)], 'denominator': d,
              'rate': rate_n[(t, c)]/d} for (t, c), d in sorted(rate_d.items())]
    manifest = {'schema': 'vpd9-raw-run-audit-v1', 'source_revision': REVISION,
        'archive_sha256': sha(archive.read_bytes()), 'git_tree_sha1': reconstructed,
        'archive_git_tree_verified': True, 'mapping_sha256': sha(mapping_raw),
        'mapping_policy': 'tool-specific TRUE capability mappings only; Ignore/Other excluded; per-run enabled detector configuration remains unknown',
        'run_rows': parsed, 'statuses': {t+':'+s: n for (t, s), n in sorted(statuses.items())},
        'rates_scope': 'DESCRIPTIVE_PRE_EXCLUSION_AUDIT_ONLY_NOT_A_HINT_DICTIONARY',
        'descriptive_successful_run_rates': rates,
        'per_run_category_support_verified': False,
        'scientific_status': 'blocked_pending_project_family_exclusion_and_holdout',
        'limitations': ['Exact builds absent from most raw outputs remain unknown; snapshot identity is not an image digest.',
            'Detector capability mappings do not prove the exact checks enabled in each historical run.',
            'Completion heuristics are tool-specific conservative evidence, not exhaustive static-analysis coverage.',
            'No rates from these pre-exclusion rows may enter a scientific hint.',
            'Curated runs retained for schema audit only; no synthetic source enters the reference cohort.'],
        'raw_runs_sha256': sha((output/'raw_tool_runs.csv').read_bytes()), 'parser_sha256': sha(Path(__file__).read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({'rows': parsed, 'statuses': manifest['statuses'], 'git_tree_verified': True}, indent=2), flush=True)
    return manifest
```

### scripts/run_vpd9_experiment.py

SHA256: `e0a491b00048db9b70a87697b5a3bd90df1c8a72ac0dd8c41b8079fd9fe61f03`

```python
"""User-operated local VPD9 experiment. Fails closed until the corpus is verified.

Without --execute, only tokenizer/full-prompt preparation is attempted. Both
paths require an independently frozen verified dictionary hash, never a pilot.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import FrozenConfig, load_verified
from vpd9.experiment import LOCAL_MODELS, development_records, execute, prepare


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dictionary', type=Path, required=True)
    p.add_argument('--dictionary-sha256', required=True)
    p.add_argument('--source', required=True)
    p.add_argument('--model', type=int, choices=LOCAL_MODELS, default=2)
    p.add_argument('--revision', required=True)
    p.add_argument('--num-contracts', type=int, default=20)
    p.add_argument('--seed', type=int, default=20261205)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    cfg = FrozenConfig(str(a.dictionary.resolve()), a.dictionary_sha256, a.source, seed=a.seed)
    load_verified(cfg)  # No cache/model/API access on a failed corpus gate.
    if not 1 <= a.num_contracts <= 250:
        p.error('Use 1..250 exposed development records')
    records = development_records(a.num_contracts, a.seed)
    prepared = prepare(records, cfg, a.model, a.revision)
    if a.execute:
        print(json.dumps(execute(prepared, a.output, user_requested_execution=True), indent=2))
    else:
        a.output.mkdir(parents=True, exist_ok=False)
        (a.output/'prepared.json').write_text(json.dumps(prepared, ensure_ascii=False, indent=2)+'\n')
        print('Prepared complete prompts only. Model weights were not loaded.')
```

### scripts/ingest_vpd9_raw_results.py

SHA256: `44844aefe45c903849f782480e26acb333f78dce5da52e2b4a28ad0f4aff5829`

```python
"""Ingest pinned raw SmartBugs results as text; never execute tools or models."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.raw_smartbugs import ingest

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--mapping', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    ingest(a.archive, a.mapping, a.output)
```

### scripts/audit_vpd9_evaluation_provenance.py

SHA256: `a756def6b4de529ebd05918fd479b618346928a7d544995755e84b09b17a94e1`

```python
"""Check upstream metadata for the exposed Ben500 cohort, without using labels."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import collections
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.corpus import lexical_hash, git_blob

PROJECT_ID = '69124966'
REVISION = 'a6ce07e6665e7b4560607808ef5f7ec15ac3948b'
BASE = 'https://gitlab.com/api/v4/projects/'+PROJECT_ID


def fetch(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '60', '-o', str(path), url], check=True)


def audit(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fetch(BASE+'/repository/tree?path=data/eval/for_detection&recursive=true&per_page=100&ref='+REVISION, output/'tree.json')
    tree = json.loads((output/'tree.json').read_text())
    files = [x for x in tree if x['type']=='blob' and x['path'].endswith('.jsonl')]
    def download(entry):
        local = output/'raw'/Path(entry['path']).name
        fetch(BASE+'/repository/files/'+quote(entry['path'], safe='')+'/raw?ref='+REVISION, local)
        raw = local.read_bytes()
        if git_blob(raw) != entry['id']:
            raise ValueError('Upstream evaluation file blob mismatch: '+entry['path'])
        return local
    with ThreadPoolExecutor(max_workers=4) as pool:
        paths = list(pool.map(download, files))
    index = collections.defaultdict(list)
    fields, sources, total = collections.Counter(), collections.Counter(), 0
    for path in sorted(paths):
        for line_number, line in enumerate(path.open(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            # The target field is deliberately excluded from every calculation
            # and from all output provenance records.
            source = row['contract']
            h = lexical_hash(source)
            if h:
                index[h].append({'upstream_file': path.name, 'line': line_number,
                    'file_name': row.get('file_name'), 'source_marker': row.get('source'),
                    'raw_code_sha256': sha(source.encode())})
            fields[canonical_fields(row)] += 1
            sources[str(row.get('source'))] += 1
            total += 1
    ben = json.loads((ROOT/'datasets/ben500/preparation.json').read_text())['records']
    joins = []
    for record in ben:
        path = ROOT/'datasets/ben500/contracts'/(record['contract_id']+'.sol')
        matches = index.get(lexical_hash(path.read_text()), [])
        joins.append({'contract_id': record['contract_id'], 'source_sha256': sha(path.read_bytes()),
            'matches': matches, 'project_identity': None, 'mainnet_source_linkage': None})
    (output/'ben500-source-joins.json').write_text(json.dumps(joins, indent=2)+'\n')
    manifest = {'version': 'vpd9-evaluation-provenance-v1', 'upstream_revision': REVISION,
        'upstream_url': 'https://gitlab.com/programmer-of-nansijie/smart-llama-dpo/-/tree/'+REVISION,
        'upstream_rows': total, 'evaluation_file_count': len(paths), 'target_fields_ignored': True,
        'schemas': dict(fields), 'source_markers': dict(sources), 'ben500_rows': len(joins),
        'ben500_rows_with_upstream_code_match': sum(bool(x['matches']) for x in joins),
        'ben500_rows_with_recovered_project': 0, 'ben500_rows_with_mainnet_source_linkage': 0,
        'project_exclusion_gate': False,
        'reason': 'Published evaluation rows identify generic source markers and filenames, not authoritative project/deployment identities.',
        'raw_files': {p.name: sha(p.read_bytes()) for p in paths},
        'joins_sha256': sha((output/'ben500-source-joins.json').read_bytes()), 'script_sha256': sha(Path(__file__).read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('raw_files',)}, indent=2))
    return manifest


def canonical_fields(row):
    return ','.join(sorted(row))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    audit(parser.parse_args().output)
```

### scripts/audit_vpd9_families.py

SHA256: `40a02e51bc0969d64c9e9c1baee5b83b85c1449244176ded473f68bd00f4a097`

```python
"""Complete source-only AST screen. Does not claim resolved project provenance."""
import argparse
import collections
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import queue
import select
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9.core import sha
from vpd9.corpus import git_blob


def audit(sources, output, workers=3):
    sources, output = Path(sources), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    fingerprint_names = ['scripts/normalize_solidity_families.cjs', 'scripts/vpd9_family_stream.cjs',
        'scripts/audit_vpd9_families.py', 'tools/solidity-parser/package-lock.json']
    initial_fingerprints = {name: sha((ROOT/name).read_bytes()) for name in fingerprint_names}
    (output/'started.json').write_text(json.dumps({'fingerprints': initial_fingerprints,
        'labels_read': False, 'workers': workers}, indent=2)+'\n')
    tree = json.loads((sources/'smartbugs-wild/tree.json').read_text())
    expected = {r['path']: r['sha'] for r in tree['tree'] if r['type'] == 'blob'}
    env = {**os.environ, 'HINTLAB_SOLIDITY_PARSER': str(ROOT/'tools/solidity-parser/node_modules/@solidity-parser/parser')}
    if not 1 <= workers <= 4:
        raise ValueError('Parser workers must be between 1 and 4')
    logs = [(output/f'parser-{i}.log').open('w') for i in range(workers)]
    def start(i):
        return subprocess.Popen(['node', '--max-old-space-size=1024', str(ROOT/'scripts/vpd9_family_stream.cjs')],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=logs[i],
            text=True, env=env, bufsize=1)
    processes = [start(i) for i in range(workers)]
    available = queue.Queue()
    for i in range(workers):
        available.put(i)
    evaluation = set()
    inventory = []
    families = collections.defaultdict(list)
    modes = collections.Counter()
    count = 0
    cache = {}
    journal = (output/'source-families.jsonl').open('w')
    def normalize(identity, raw):
        i = available.get()
        process = processes[i]
        try:
            process.stdin.write(json.dumps({'id': identity, 'source': raw.decode('utf-8-sig', errors='replace')})+'\n')
            process.stdin.flush()
            if not select.select([process.stdout], [], [], 90)[0]:
                raise TimeoutError('AST parse exceeded 90 seconds')
            line = process.stdout.readline()
            if not line:
                raise RuntimeError('AST normalizer stopped')
            return json.loads(line)
        except (TimeoutError, RuntimeError, BrokenPipeError):
            process.kill()
            process.wait()
            processes[i] = start(i)
            return {'id': identity, 'mode': 'parser_resource_unknown', 'family_sha256': sha(b'resource-unknown\n'+raw),
                    'warning': 'Parser timeout/resource failure. Quarantine; no structural independence established.'}
        finally:
            available.put(i)
    def accept(identity, raw_hash, group, row):
        nonlocal count
        row = {**row, 'id': identity, 'raw_sha256': raw_hash, 'group': group}
        cache[raw_hash] = row
        inventory.append(row)
        journal.write(json.dumps(row)+'\n')
        modes[group+':'+row['mode']] += 1
        if group == 'evaluation':
            evaluation.add(row['family_sha256'])
        else:
            families[row['family_sha256']].append(identity)
        count += 1
        if count % 1000 == 0:
            journal.flush()
            print('AST_SCREEN', count, flush=True)
    def inputs():
        for directory in ('datasets/ben500/contracts', 'only contracts'):
            for p in sorted((ROOT/directory).glob('*.sol')):
                yield str(p.relative_to(ROOT)), p.read_bytes(), 'evaluation'
        with tarfile.open(sources/'smartbugs-wild/source.tar.gz', 'r:gz') as archive:
            for member in archive:
                if not member.isfile():
                    continue
                path = member.name.split('/', 1)[-1]
                if path.startswith('contracts/') and path.endswith('.sol'):
                    raw = archive.extractfile(member).read()
                    if git_blob(raw) != expected.get(path):
                        raise ValueError('Source archive blob changed')
                    yield 'smartbugs:'+Path(path).stem, raw, 'reference'
    try:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            pending = collections.deque()
            for identity, raw, group in inputs():
                h = sha(raw)
                if h in cache:
                    accept(identity, h, group, cache[h])
                else:
                    pending.append((identity, h, group, pool.submit(normalize, identity, raw)))
                if len(pending) >= workers*2:
                    identity, h, group, future = pending.popleft()
                    accept(identity, h, group, future.result())
            while pending:
                identity, h, group, future = pending.popleft()
                accept(identity, h, group, future.result())
    finally:
        journal.close()
        for process in processes:
            process.stdin.close()
            process.wait(timeout=60)
        for log in logs:
            log.close()
    if initial_fingerprints != {name: sha((ROOT/name).read_bytes()) for name in fingerprint_names}:
        raise ValueError('Normalizer or audit code changed during scan; no final manifest written')
    overlap = evaluation & families.keys()
    excluded = sorted(i for h in overlap for i in families[h])
    manifest = {'version': 'vpd9-ast-screen-v1', 'labels_read': False,
        'evaluation_sources': sum(r['group']=='evaluation' for r in inventory),
        'reference_sources': sum(r['group']=='reference' for r in inventory),
        'reference_families': len(families), 'overlapping_families': len(overlap),
        'excluded_reference_ids': excluded, 'modes': dict(modes),
        'project_exclusion_status': 'unresolved_evaluation_and_wild_project_identity',
        'limitations': ['AST shapes are conservative candidate groupings, not semantic equivalence.',
            'Parse fallback retains identifiers; source fragments and project closure remain unresolved.',
            'Completed AST pass is not by itself permission to pass the project exclusion gate.'],
        'fingerprints': initial_fingerprints,
        'inventory_sha256': sha((output/'source-families.jsonl').read_bytes())}
    (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k != 'excluded_reference_ids'}, indent=2))
    return manifest


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--workers', type=int, default=3)
    a = p.parse_args()
    audit(a.sources, a.output, a.workers)
```

### scripts/finalize_vpd9_audit.py

SHA256: `29f4bf774b6b064790f360251d78a5f7abc77df47ba70084c4bcff5582aee690`

```python
"""Reconcile completed local audits. Never creates a verified dictionary.

Raw historical alert fractions remain descriptive and pre-exclusion. Unknown
project identity, coverage or holdout evidence cannot be cleared by an AST pass.
"""
import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vpd9 import VERSION
from vpd9.core import GATES, sha


def file_sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def checked(path, digest):
    if file_sha(path) != digest:
        raise ValueError('Evidence SHA256 mismatch: '+str(path))


def finalize(evidence, references, output):
    evidence, references, output = map(Path, (evidence, references, output))
    raw_dir = evidence/'raw-runs-complete'
    eval_dir = evidence/'evaluation-provenance'
    ast_dir = evidence/'family-audit-final'
    raw = json.loads((raw_dir/'manifest.json').read_text())
    evaluation = json.loads((eval_dir/'manifest.json').read_text())
    ast = json.loads((ast_dir/'manifest.json').read_text())
    checked(raw_dir/'raw_tool_runs.csv', raw['raw_runs_sha256'])
    checked(ROOT/'vpd9/raw_smartbugs.py', raw['parser_sha256'])
    checked(evidence/'smartbugs-results-pinned.tar.gz', raw['archive_sha256'])
    checked(eval_dir/'ben500-source-joins.json', evaluation['joins_sha256'])
    checked(ROOT/'scripts/audit_vpd9_evaluation_provenance.py', evaluation['script_sha256'])
    checked(ast_dir/'source-families.jsonl', ast['inventory_sha256'])
    for name, digest in ast['fingerprints'].items():
        checked(ROOT/name, digest)
    started = json.loads((ast_dir/'started.json').read_text())
    if started['fingerprints'] != ast['fingerprints'] or raw['archive_git_tree_verified'] is not True:
        raise ValueError('Incomplete or changed audit lineage')

    with references.open(newline='') as stream:
        refs = list(csv.DictReader(stream))
    ref_index = {r['contract_id']: r for r in refs}
    if len(ref_index) != len(refs):
        raise ValueError('Duplicate reference source ID')
    inventory = [json.loads(line) for line in (ast_dir/'source-families.jsonl').read_text().splitlines()]
    ast_index = {r['id']: r for r in inventory}
    if len(ast_index) != len(inventory):
        raise ValueError('Duplicate AST source ID')
    # Resolve by stable source IDs and require complete source/hash equality.
    wild = {k: r for k, r in ref_index.items() if k.startswith('smartbugs:')}
    ast_ref = {k: r for k, r in ast_index.items() if r['group'] == 'reference'}
    if set(wild) != set(ast_ref):
        raise ValueError('AST/reference cohort mismatch')
    if len(ast_ref) != ast['reference_sources'] or len({r['family_sha256'] for r in ast_ref.values()}) != ast['reference_families']:
        raise ValueError('AST reference/family counts disagree')
    for key, row in wild.items():
        if row['raw_sha256'] != ast_ref[key]['raw_sha256']:
            raise ValueError('AST/reference source hash mismatch')
    modes = collections.Counter(r['group']+':'+r['mode'] for r in inventory)
    if dict(modes) != ast['modes']:
        raise ValueError('AST mode counts disagree')
    eval_families = {r['family_sha256'] for r in inventory if r['group'] == 'evaluation'}
    overlap = sorted(k for k, r in ast_ref.items() if r['family_sha256'] in eval_families)
    if overlap != ast['excluded_reference_ids']:
        raise ValueError('AST exclusions disagree with inventory')
    if len(eval_families & {r['family_sha256'] for r in ast_ref.values()}) != ast['overlapping_families']:
        raise ValueError('AST overlapping-family counts disagree')
    if sum(r['group'] == 'evaluation' for r in inventory) != ast['evaluation_sources']:
        raise ValueError('Evaluation inventory count mismatch')

    raw_counts = collections.Counter()
    keys, raw_addresses = set(), set()
    versions = collections.Counter()
    with (raw_dir/'raw_tool_runs.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            key = (row['dataset'], row['tool'], row['address'])
            if key in keys:
                raise ValueError('Duplicate archived raw run identity')
            keys.add(key)
            raw_counts[':'.join((row['dataset'], row['tool'], row['run_status']))] += 1
            versions[row['tool_build_status']] += 1
            if row['dataset'] == 'icse20':
                raw_addresses.add(row['address'])
    if len(keys) != raw['run_rows']:
        raise ValueError('Raw run counts disagree')
    reconciled = collections.Counter()
    for key, n in raw_counts.items():
        dataset, tool, status = key.split(':')
        reconciled[tool+':'+status] += n
    if dict(reconciled) != raw['statuses']:
        raise ValueError('Raw status counts disagree')

    output.mkdir(parents=True, exist_ok=False)
    overlapping = set(overlap)
    reason_counts = collections.Counter()
    with (output/'reference_quarantine.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=['contract_id', 'source', 'raw_sha256',
            'ast_mode', 'observed_ast_family_match', 'strict_eligible', 'reasons'])
        writer.writeheader()
        for key, row in ref_index.items():
            reasons = ['evaluation_project_identity_unknown', 'new_holdout_not_reserved']
            family = ast_ref.get(key)
            if key in wild:
                reasons.append('historical_tool_build_and_enabled_category_coverage_unverified')
                if family['mode'] not in ('ast_alpha_candidate', 'ast_identity'):
                    reasons.append('ast_structure_unresolved')
            else:
                reasons.extend(['source_to_mainnet_linkage_unverified', 'unique_report_issue_identity_unverified',
                                'not_in_wild_ast_screen'])
            if key in overlapping:
                reasons.append('observed_evaluation_ast_family_overlap')
            if row['evaluation_raw_match'] == 'True':
                reasons.append('observed_evaluation_raw_overlap')
            if row['evaluation_lexical_match'] == 'True':
                reasons.append('observed_evaluation_token_overlap')
            reason_counts.update(reasons)
            writer.writerow({'contract_id': key, 'source': row['source'], 'raw_sha256': row['raw_sha256'],
                'ast_mode': family['mode'] if family else 'not_screened',
                'observed_ast_family_match': key in overlapping, 'strict_eligible': False,
                'reasons': json.dumps(reasons)})
    gates = {k: False for k in GATES}
    gates['source_lineage'] = True
    wild_addresses = {r['address'] for r in wild.values()}
    result = {'version': VERSION, 'portal_id': 10, 'scientific_status': 'blocked_scientific_gates',
        'actual_model_calls': 0, 'remote_sync_calls': 0, 'deployed': False,
        'reference_sources': len(refs), 'wild_sources': len(wild), 'strict_eligible_sources': 0,
        'raw_run_rows_all_datasets': len(keys), 'raw_statuses_by_dataset_tool': dict(raw_counts),
        'raw_build_evidence': dict(versions),
        'raw_wild_addresses': len(raw_addresses), 'raw_wild_addresses_without_source': len(raw_addresses-wild_addresses),
        'wild_sources_without_raw_run': len(wild_addresses-raw_addresses),
        'ast_evaluation_sources': ast['evaluation_sources'], 'ast_reference_sources': ast['reference_sources'],
        'ast_modes': ast['modes'], 'observed_ast_matching_wild_sources': len(overlap),
        'ast_reference_families': ast['reference_families'],
        'ben500_upstream_code_matches': evaluation['ben500_rows_with_upstream_code_match'],
        'ben500_recovered_project_ids': evaluation['ben500_rows_with_recovered_project'],
        'quarantine_reasons_nonexclusive': dict(reason_counts), 'gates': gates,
        'limitations': ['No verified reference dictionary and no real model predictions exist.',
            'Raw success heuristics and capability mappings do not prove per-run category coverage.',
            'AST screen covers Wild; DAppSCAN remains entirely quarantined without AST clearance.',
            'Observed family matches warrant exclusion; unmatched sources do not prove project independence.',
            'All existing 250/500 development sources are exposed; no blind holdout was reserved.',
            'Counts from raw-run diagnostics are pre-exclusion, not usable hint rates.'],
        'artifacts': {'reference_quarantine.csv': file_sha(output/'reference_quarantine.csv')},
        'inputs': {str(p.resolve()): file_sha(p) for p in [references, raw_dir/'manifest.json',
            eval_dir/'manifest.json', ast_dir/'manifest.json']},
        'script_sha256': file_sha(Path(__file__))}
    (output/'readiness.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ('raw_statuses_by_dataset_tool', 'inputs')}, indent=2))
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence', type=Path, required=True)
    p.add_argument('--references', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    finalize(a.evidence, a.references, a.output)
```

### scripts/vpd9_family_stream.cjs

SHA256: `70823aaa661a966bd3a57e08dfdc0d59054f446bd5491d2c4c5f8a24397e797e`

```javascript
/* Streaming adapter for the existing, unchanged conservative AST family audit.
 * Solidity is parsed as data, never compiled or executed.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const readline = require('readline');
const original = fs.readFileSync(path.join(__dirname, 'normalize_solidity_families.cjs'), 'utf8');
const boundary = original.indexOf("const input=JSON.parse(fs.readFileSync(0,'utf8'))");
if (boundary < 0) throw new Error('Existing normalizer interface changed');
const normalize = new Function('require', 'process', original.slice(0, boundary) + '\nreturn normalize;')(require, process);
const digest = s => crypto.createHash('sha256').update(s).digest('hex');
const rl = readline.createInterface({input: process.stdin, crlfDelay: Infinity});
rl.on('line', line => {
  const item = JSON.parse(line);
  const n = normalize(item.source);
  const value = {id: item.id, mode: n.mode,
    family_sha256: digest(n.mode + '\n' + n.canonical), warning: n.warning};
  process.stdout.write(JSON.stringify(value) + '\n');
});
```

### tests/test_vpd9.py

SHA256: `fab42b437069a294b511636c46ba2f931b75b8908ed1ee050b0c18929cef516d`

```python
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
                 'gates': {k: True for k in GATES}, 'artifacts': {'rows.csv': sha(artifact.read_bytes())},
                 'metrics': {'fixture_source': {'r': {'count': 1, 'denominator': 2, 'rate': .5,
                     'metric_kind': 'historical_tool_alert_rate', 'unit': 'successful_supported_tool_run'}}}}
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
```

### tests/test_vpd9_experiment.py

SHA256: `261566172c820316c7fadef47c88fb85092fdc4a7979b6aa6a9b35bb5338468d`

```python
"""User runner tested only with explicit synthetic corpora and mock inference."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from vpd9.core import FrozenConfig, GATES, sha
from vpd9.experiment import development_records, execute, prepare
from vpd9.study import QWEN_REVISION, tokenizer


ROOT = Path(__file__).resolve().parents[1]


class ExperimentGateTests(unittest.TestCase):
    def test_development_selection_is_repeatable_and_has_verified_source_hashes(self):
        a = development_records(3, 20261205)
        self.assertEqual(a, development_records(3, 20261205))
        self.assertNotEqual(a, development_records(3, 20261206))
        self.assertEqual(len({r['contract_id'] for r in a}), 3)
        for row in a:
            self.assertEqual(sha(Path(row['path']).read_bytes()), row['source_sha256'])

    def test_pilot_rejected_before_any_tokenizer_or_model_factory(self):
        pilot = ROOT/'knowledge/vpd9/pilot/vulnerability_priors.json'
        cfg = FrozenConfig(str(pilot), sha(pilot.read_bytes()), 'dappscan_readme')
        factory = Mock(side_effect=AssertionError('Factory must not be called'))
        with self.assertRaisesRegex(ValueError, 'gate'):
            prepare([], cfg, 2, QWEN_REVISION, tokenizer_factory=factory)
        factory.assert_not_called()

    def test_execute_requires_explicit_request_before_any_other_action(self):
        with self.assertRaisesRegex(ValueError, 'explicit'):
            execute({}, Path('never-created'), user_requested_execution=False)


class OfflineExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tok = tokenizer()

    def test_source_only_backend_paired_database_frozen_prompts_and_errors(self):
        import experiment_runner as er
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            source = r/'fixture.sol';source.write_text('contract Fixture {}')
            rec = {'contract_id': 'private-id', 'path': str(source), 'source_sha256': sha(source.read_bytes()),
                   'truth': 1, 'project': 'private-project'}
            evidence = r/'rows.csv';evidence.write_text('synthetic fixture only\n')
            dictionary = r/'dictionary.json'
            payload = {'schema': 'vpd9-row-level-v1', 'status': 'verified_eth_corpus', 'aggregate_pilot': False,
                'fixture_only': True, 'gates': {k: True for k in GATES},
                'artifacts': {'rows.csv': sha(evidence.read_bytes())},
                'evaluation_allowlist': {rec['contract_id']: rec['source_sha256']},
                'metrics': {'fixture': {'a': {'count': 1, 'denominator': 10, 'rate': .1,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'},
                    'b': {'count': 3, 'denominator': 10, 'rate': .3,
                    'unit': 'successful_supported_tool_run', 'metric_kind': 'historical_tool_alert_rate'}}}}
            dictionary.write_text(json.dumps(payload))
            cfg = FrozenConfig(str(dictionary), sha(dictionary.read_bytes()), 'fixture')
            tok_factory = lambda mid, rev: (self.tok, {'id': mid, 'revision': rev, 'name': 'fixture',
                                                       'repo': 'fixture', 'snapshot': 'fixture'})
            frozen = prepare([rec], cfg, 2, QWEN_REVISION, tokenizer_factory=tok_factory)
            with self.assertRaisesRegex(ValueError, 'Synthetic'):
                execute(frozen, r/'never-real', user_requested_execution=True)
            self.assertFalse((r/'never-real').exists())
            calls = []
            def predict(code, hints):
                self.assertNotIn('private', code+json.dumps(hints))
                calls.append((code, hints))
                if len(calls) == 3:
                    raise RuntimeError('injected model error')
                return {'status': 'ok', 'prediction': 0, 'raw_output': 'no', 'input_truncated': False}
            result = execute(frozen, r/'run', user_requested_execution=True,
                             tokenizer_factory=tok_factory, backend_factory=lambda _: predict)
            self.assertEqual(result['actual_model_calls'], 0)
            self.assertEqual(result['mock_backend_calls'], 5)
            with er.database(result['database']) as db:
                exps = db.execute('SELECT config FROM experiments').fetchall()
                rows = db.execute('SELECT status,prediction,payload FROM predictions').fetchall()
            self.assertEqual(len(exps), 4)
            self.assertTrue(all(json.loads(x['config'])['demo'] for x in exps))
            self.assertEqual(len(rows), 8)
            self.assertTrue(any(x['status'] == 'error' and x['prediction'] is None for x in rows))
            baseline = [json.loads(x['payload']) for x in rows if json.loads(x['payload'])['arm'] == 'baseline']
            self.assertEqual(len({x['inference_id'] for x in baseline}), 1)
            frozen['prepared'][0]['arms']['rates']['bundle']['metadata']['vpd9'] += ' tampered'
            with self.assertRaisesRegex(ValueError, 'changed'):
                execute(frozen, r/'tampered', user_requested_execution=True,
                        tokenizer_factory=tok_factory, backend_factory=Mock())
            rec['source_sha256'] = '0'*64
            with self.assertRaisesRegex(ValueError, 'screened'):
                prepare([rec], cfg, 2, QWEN_REVISION, tokenizer_factory=Mock())


if __name__ == '__main__':
    unittest.main()
```

### tests/test_vpd9_raw.py

SHA256: `26c9d3d77080f22694b9f020d5362ff0411f611f21b73b8b0ee1be1c94bb5e80`

```python
"""Raw-output regressions: tool failure cannot be silently interpreted as clean."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from vpd9.raw_smartbugs import GitTree, classify, detector_names, parse_mapping


class RawRunTests(unittest.TestCase):
    def test_explicit_mythril_success_and_failures(self):
        data = {'analysis': {'success': True, 'error': None, 'issues': []}}
        self.assertEqual(classify('mythril', data, json.dumps(data['analysis']))[0], 'success')
        self.assertEqual(classify('mythril', data, 'Traceback (most recent call last)')[0], 'failed_or_incomplete')
        self.assertEqual(classify('mythril', data, None)[0], 'unknown')
        self.assertEqual(classify('mythril', {'analysis': {'success': False, 'error': 'failure'}}, 'output')[0], 'failed_or_incomplete')
        self.assertEqual(classify('mythril', {'analysis': None}, '')[0], 'unknown')

    def test_maian_false_flags_without_deployment_are_not_clean(self):
        data = {'analysis': {'is_prodigal_vulnerable': False, 'is_suicidal_vulnerable': False}}
        self.assertEqual(detector_names('maian', data), [])
        self.assertEqual(classify('maian', data, 'Cannot deploy the contract')[0], 'failed_or_incomplete')
        self.assertEqual(classify('maian', data, '')[0], 'unknown')

    def test_empty_array_does_not_establish_completed_execution(self):
        for tool in ['osiris', 'oyente', 'slither', 'smartcheck', 'manticore']:
            with self.subTest(tool=tool):
                self.assertEqual(classify(tool, {'analysis': []}, '')[0], 'unknown')

    def test_slither_count_must_agree_with_completion_log(self):
        data = {'analysis': [{'check': 'reentrancy-eth'}]}
        self.assertEqual(classify('slither', data, 'a.sol analyzed (1 contracts), 1 result(s) found')[0], 'success')
        self.assertEqual(classify('slither', data, 'a.sol analyzed (1 contracts), 2 result(s) found')[0], 'unknown')
        self.assertEqual(classify('slither', data, 'Compilation failed')[0], 'failed_or_incomplete')

    def test_mapping_is_tool_specific_and_missing_is_unknown(self):
        raw = b'Tools,Vulnerability name,reentrancy,arithmetic,Other,Ignore\na,same,TRUE,,,\nb,same,,TRUE,,\nc,quality,,,TRUE,\n'
        mapping, support = parse_mapping(raw)
        self.assertEqual(mapping[('a', 'same')], 'reentrancy')
        self.assertEqual(mapping[('b', 'same')], 'arithmetic')
        self.assertNotIn(('c', 'quality'), mapping)
        self.assertNotIn('c', support)

    def test_git_tree_matches_git_including_nested_and_executable(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            (root/'nested').mkdir()
            (root/'nested/b').write_bytes(b'contents\n')
            (root/'a').write_bytes(b'executable\n');(root/'a').chmod(0o755)
            subprocess.run(['git', '-C', str(root), 'add', 'a', 'nested/b'], check=True)
            expected = subprocess.check_output(['git', '-C', str(root), 'write-tree'], text=True).strip()
            tree = GitTree();tree.add('nested/b', b'contents\n');tree.add('a', b'executable\n', executable=True)
            self.assertEqual(tree.digest(), expected)
            nested = GitTree();nested.add('only/a', b'x')
            self.assertEqual(len(nested.digest()), 40)
            with self.assertRaises(ValueError):GitTree().add('../unsafe', b'x')


if __name__ == '__main__':
    unittest.main()
```

### tests/test_vpd9_families.py

SHA256: `84ab469b14ab19942e3e92417bcf3f183e7cbbd246eed4db2c13f9547caad748`

```python
"""Streaming family fingerprints must equal the preexisting batch auditor."""
import json
import os
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StreamingFamilyTests(unittest.TestCase):
    def test_batch_stream_parity_including_unsafe_and_parser_fallback(self):
        sources = [
            'contract C { function f(uint x) public pure returns(uint){ return x+1; } }',
            'contract C { function f(uint y) public pure returns(uint){ return y+1; } }',
            'contract C is Base { function f(uint x) public { consume(x); } }',
            'contract C { function broken( ',
        ]
        inputs = [{'id': str(i), 'source': source} for i, source in enumerate(sources)]
        env = {**os.environ, 'HINTLAB_SOLIDITY_PARSER': str(ROOT/'tools/solidity-parser/node_modules/@solidity-parser/parser')}
        batch = subprocess.run(['node', str(ROOT/'scripts/normalize_solidity_families.cjs')],
            input=json.dumps(inputs), text=True, capture_output=True, check=True, env=env, timeout=30)
        stream = subprocess.run(['node', str(ROOT/'scripts/vpd9_family_stream.cjs')],
            input=''.join(json.dumps(row)+'\n' for row in inputs), text=True,
            capture_output=True, check=True, env=env, timeout=30)
        expected = json.loads(batch.stdout)
        observed = [json.loads(line) for line in stream.stdout.splitlines()]
        self.assertEqual(len(expected), len(observed))
        for a, b in zip(expected, observed):
            self.assertEqual((a['id'], a['mode'], a['normalized_sha256'], a['warning']),
                             (b['id'], b['mode'], b['family_sha256'], b['warning']))
            self.assertNotIn('canonical', b)
        self.assertEqual(observed[0]['family_sha256'], observed[1]['family_sha256'])
        self.assertEqual(observed[2]['mode'], 'ast_identity')
        self.assertTrue(observed[3]['mode'].endswith('fallback'))


if __name__ == '__main__':
    unittest.main()
```

### portal_assets/vpd9.html

SHA256: `b98749d3246bea14b5d667b9626131e9cc88cd7f704382d42c5efb72ac2096a7`

```html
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
    code{direction:ltr;unicode-bidi:isolate}p{max-width:80ch}progress{width:100%;height:22px}
  </style>
</head>
<body><main>
  <a href="/">חזרה לפורטל</a>
  <h1>VPD9 · רמז 10</h1>
  <p>מילון שיעורים היסטוריים · גרסה 0.4.0 · 5 בדצמבר 2026</p>
  <section class="gate">
    <h2>חסום לניסוי מדעי · חיבור טכני הושלם</h2>
    <p>נתוני המקור הורדו ונבדקו ברמת שורה. נבדקו גם פלטי כלים גולמיים ונתוני מקור של חוזי ההערכה. עדיין חסרים זיהוי פרויקטים, כיסוי קטגוריות בכל הרצת כלי, קישור מקורות ביקורת ל־Mainnet וזהות ממצאים, ו־holdout חדש. לא הופק מילון מאומת ולא בוצעו חיזויי מודל אמיתי.</p>
    <ol class="steps" aria-label="התקדמות"><li>✓ שחזור פיילוט</li><li>✓ ארכוב מקורות</li><li>✓ טבלאות ברמת שורה</li><li>✓ בדיקות טכניות</li><li>חסום: אישור מדעי</li></ol>
  </section>
  <section id="continuation-progress">
    <h2>התקדמות בדיקת הנתונים · v0.4</h2>
    <p><strong>95 בדיקות קוד עברו · 2,500 בדיקות קלט מלאות · 0 קריאות למודל אמיתי.</strong></p>
    <p>סריקת משפחות חדשה ומתועדת: 64,568 מתוך 64,568 מקורות — הסתיימה. נמצאו 72 קובצי Wild תואמים ב־47 משפחות מועמדות; 589 קובצי Wild לא קיבלו פענוח AST מלא.</p>
    <progress value="64568" max="64568" aria-label="מקורות שעברו סריקת משפחות">100%</progress>
    <p>378,774 רשומות כלי גולמיות נקראו. מתוכן 658 רשומות curated נשמרות לבדיקת מבנה בלבד, ואינן מצטרפות לקורפוס הייחוס.</p>
    <p>נמצא קוד המקור הציבורי של כל 500 חוזי ההערכה, אך לא נמצא מיפוי מוסמך שלהם לפרויקטים. לכן סריקת קוד, גם כשהיא שלמה, אינה מספיקה לאישור הפרדת פרויקטים.</p>
    <p><strong>מה אפשר לעשות כעת?</strong> בדיקת קלט טכנית בלבד. הרצת VPD9 על מודל נשארת חסומה עד השלמת תנאי הסף או החלטה מפורשת על פרוטוקול מחקר אחר.</p>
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
      <tr><td>קובץ סיכום SmartBugs</td><td>47,451 כתובות; 329,896 רשומות כלי</td><td>120 כתובות ללא מקור; 67 מקורות ללא תוצאה; סטטוס הרצה חסר בסיכום</td></tr>
    </tbody></table></div>
    <p>בסריקה מול 500 מקורות Ben500 ו־16,670 קבצים במאגר ההערכה הישן נמצאו 947 שורות מקור זהות בבייטים ו־1,016 שורות תואמות לאחר נרמול טוקנים. הספירות חופפות זו לזו. אלה תוצאות סריקת הטקסט הראשונית בכל מקורות הייחוס, לרבות DAppSCAN. סריקת AST החדשה מכסה Wild בלבד. אף אחת מהסריקות אינה מוכיחה הפרדת פרויקטים מלאה.</p>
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
```

### portal_assets/vpd9-summary.json

SHA256: `75ec30fa5949599f0bb10c34cd48cdf31fd1d51ede39a50e03af26c9a12ba29d`

```json
{
  "name": "VPD9",
  "portal_id": 10,
  "version": "0.4.0",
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
    "Raw tool logs have been ingested; exact builds and per-run enabled-category coverage remain unverified.",
    "Complete AST screen found 72 matching Wild files in 47 candidate families; evaluation and Wild project identities remain unresolved.",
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
  ],
  "continuation": {
    "raw_run_rows_all_datasets": 378774,
    "raw_run_rows_icse20": 378116,
    "curated_rows_schema_audit_only": 658,
    "raw_archive_git_tree_verified": true,
    "ben500_upstream_source_matches": 500,
    "ben500_authoritative_project_ids_recovered": 0,
    "project_tests_passed": 95,
    "preflight_prompts_v04": 2500,
    "actual_model_calls": 0,
    "ast_status": "completed_observed_overlap_screen",
    "last_reported_ast_sources": 64568,
    "ast_total_sources": 64568,
    "ast_reference_sources": 47398,
    "ast_evaluation_sources": 17170,
    "ast_matching_wild_sources": 72,
    "ast_matching_families": 47,
    "ast_reference_token_fallback_sources": 589
  }
}
```

## שינויי החיבור לפורטל הקיים

זהו diff מבודד של תוספות v0.3 כנגד מצב הקבצים שהיה קיים בתחילת VPD9,
ולא diff של כל השינויים המקומיים של המשתמש מול Git HEAD. נכסי vpd9
הנוכחיים בנספח הקודם הם גרסת v0.4.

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

## תקציר תוצאת הבדיקות

```text
Ran 95 tests in 18.230s
OK
```

## בקשה מומלצת לצ׳אט המבקר

אנא בדוק באופן ביקורתי את מסמך המסירה, המניפסטים והקוד המצורף. הפרד
בין תקלות שניתן לתקן בקוד לבין מידע שלא קיים במקורות. האם נכון להמשיך
להשגת מקורות ו־holdout שעומדים בפרוטוקול המקורי, או להגדיר פיילוט
חקרני מוגבל? הצע צעד הבא קונקרטי, תנאי קבלה ומגבלות על המסקנות. אל
תניח שהמשתמש אישר שינוי מתודולוגיה או הרצת מודל, ואל תמציא נתוני
פרויקט, תצורת checks, ממצאים ייחודיים או שיפור ביצועים.
