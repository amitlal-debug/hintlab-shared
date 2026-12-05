# HintLab VPD9 — סקירה עצמאית של מחזור 200 +161

תאריך הדוח: 6 בדצמבר 2026. מסלול חקרני בלבד; שם הפרויקט VPD9, מזהה 10 בפורטל.

## התוצאה וההחלטה

כלל שיפור המועמד עבר: **False**. כלל התרומה של התדירויות בגרסה החדשה עבר: **True**. הצלחה כוללת לפי הפרוטוקול הקפוא: **False**.

בסיס ההשוואה: 161 מקורות בעלי פלט תקף בכל עשר הזרועות (חמש בכל גרסה), מתוך 161 מתוכננים. שינויים בהכרעת baseline בין שתי הגרסאות: 0.

אין להתייחס לאי־עמידה בכלל כאל הצלחה. שיפור במדד בודד מדווח לצד החמרות בשאר המדדים. אין טענת מובהקות, הכללה או הצלחה חוצת מודלים.

## הסמכות והיקף העבודה

המשתמש אישר עדכון ופריסה של הפורטל הקיים, הודעה לבן, מחזור מודל מקומי של 200 קבצים לניתוח ושיפור ואז בדיקה נפרדת. לאחר בדיקת זמינות המשפחות אישר 200 +161. לא הופעל API מודל בתשלום. לא חודשו ניסויים היסטוריים ולא אופס מאגר התוצאות.

## נתוני הייחוס והמילון

SmartBugs Wild בלבד; DAppSCAN הוחרג. הייחוס מייצג התראות היסטוריות של כלים, לא אבחוני אמת של חולשות. הכלי הראשי Mythril נבחר לפי איכות עדות ההצלחה לפני תוצאות המודלים. אין שינוי במילון במהלך מחזור זה.

47,398 קובצי מקור התחלתיים −72 בחפיפות/משפחות −589 עם פענוח לא תקין −395 כפילויות =46,342 מקורות ייחוס. מתוכם 40,968 בעלי עדות הצלחה ברמת Mythril; 5,133 ריצות כושלות/חלקיות ו־241 לא מאומתות אינם במכנה. כיסוי בדיקות לכל קטגוריה אינו מאומת.

| קטגוריה | מונה | מכנה | שיעור התראות |
|---|---:|---:|---:|
| access_control | 1063 | 40968 | 2.594708% |
| arithmetic | 18260 | 40968 | 44.571373% |
| front_running | 1991 | 40968 | 4.859891% |
| reentrancy | 8310 | 40968 | 20.284124% |
| unchecked_low_calls | 441 | 40968 | 1.076450% |

אין להסיק משיעורים אלה שכיחות אמיתית של חולשות או הסתברות אישית לחוזה. אותו רמז קבוע נשלח לכל מקור. השערים של המסלול המדעי המחמיר נשארו חסומים וללא הקלה.

## מדגם, הפרדה וחשיפה

| קבוצה | מקורות/משפחות | מתוך Dev250 החשוף | שימוש |
|---|---:|---:|---|
| פיתוח | 200 | 74 | הרצת v2, ניתוח שגיאות ובחירת מועמד יחיד |
| בדיקה נפרדת | 161 | 61 | v2 ו־v3 ללא כוונון נוסף |

נבנה איחוד משפחות מחוברות לפי raw, lexical ו־AST שמרני; נכללו רק מקורות UTF-8 עם פענוח AST מוצלח. נבחר נציג מינימלי לקסיקוגרפית למשפחה והוגרל סדר עם seed20261206 ללא שימוש בתוויות. 383 מקורות מתאימים התכנסו ל־361 משפחות. שתי הקבוצות אינן חופפות לפי הבדיקות האלה, ואינן חופפות למשפחות של 100 המקורות במחזור הקודם.

מקור יחיד מהפיילוט old20 שלא נכלל ב־old100, sc_f65a5f65abeb23f5.sol, הוכנס במוצהר לפיתוח בלבד; קבוצת הבדיקה אינה חופפת גם למשפחות old20.

Ben500 כולו כבר חשוף לפיתוח בפרויקט; זו אינה בדיקה עיוורת. אין מזהי פרויקטים מהימנים, ולכן אין הבטחת הפרדת פרויקטים. AST שמרני אינו מזהה כל near-clone, לרבות שינויים בשמות ציבוריים. יחידת המדידה היא קובץ מקור Solidity, ולעיתים קטע קוד, ולא פריסה עצמאית של חוזה.

Mistral נבחר בעקבות תוצאות הפיתוח החיוביות הקודמות, ולכן קיימת הטיית בחירת מודל. אין להסיק מכך הצלחה בשני מודלים; Qwen לא שיחזר את השיפור במחזור הקודם.

## ניתוח development200 ובחירת המועמד

בוצעו 1,000 קריאות מקומיות אמיתיות, ללא mocks. שני פלטים ב־neutral לא תקפים; בשאר הזרועות 200 פלטים תקפים. ההשוואה המחמירה לכל חמש הזרועות נעשית גם על common198.

| זרוע | Positive F1 | Macro-F1 | MCC | Recall | Precision | FPR | תיקונים / קלקולים |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.570281 | 0.430836 | -0.005031 | 0.797753 | 0.443750 | 0.801802 | 0 / 0 |
| neutral | 0.483721 | 0.435231 | -0.094192 | 0.590909 | 0.409449 | 0.681818 | 14 / 19 |
| categories | 0.531646 | 0.425332 | -0.065600 | 0.707865 | 0.425676 | 0.765766 | 8 / 12 |
| rates | 0.570175 | 0.500204 | 0.068726 | 0.730337 | 0.467626 | 0.666667 | 17 / 8 |
| permuted | 0.550000 | 0.437500 | -0.027955 | 0.741573 | 0.437086 | 0.765766 | 6 / 7 |

בפיתוח200 לא שוחזר שיפור Positive F1. הושג שיפור ב־Macro-F1/MCC וב־FPR לצד ירידת Recall. בהשוואה הישירה, rates צדק ב־15 קבצים שבהם permuted טעה; ההפך אירע ב־5. ששת הקלקולים החיוביים מול baseline נושאים תווית timestamp_dependency, שאינה בחמש קטגוריות המילון. זהו אבחון תיאורי ולא הוכחת סיבתיות.

מועמד יחיד: partial-scope-v3, גרסה vpd9-exploratory-1.2.0. שונו רק שורות המסגור וההנחיה: הרשימה מתוארת כחלקית, ויש לבדוק חולשות קונקרטיות גם מחוץ לה. לא נוספו קטגוריות, שיעורים, תוויות, דוגמאות או ספים. ה־NEUTRAL המקורי מיובא ללא שינוי תוכן ומותאם למספר הטוקנים החדש. v1 נשאר ברירת מחדל; priority-v2 נשמר בייט־לבייט.

הנחיית המועמד המדויקת:

> Check the listed categories in order, and also check for vulnerabilities outside this partial list. Answer 'yes' only for a concrete flaw in the supplied code (listed or unlisted); answer 'no' if the code appears adequately protected. This constant reference is not evidence that this contract is vulnerable or safe.

הערת תיעוד: docstring שהועתק מ־v2 ב־partial_scope.py עדיין מזכיר old20. מקור בחירת v3 בפועל הוא development200 כפי שמתועד בקיבוע; השורה הקוסמטית לא שונתה לאחר ההקפאה כדי לשמור על חתימת הקובץ.

## הקפאה וכלל ההצלחה

המועמד והפרוטוקול הוקפאו לפני כל תחזית על evaluation161. לא הוחלף מדד ראשי בעקבות תוצאות הבדיקה. הדיון עם המשתמש בחשיבות Macro-F1 תועד, אך כלל המעבר המקורי דורש גם Positive F1 וגם Macro-F1.

לשיפור המועמד נדרשים על אותו חיתוך תקף: F1 ו־Macro-F1 של rates גבוהים משל v2, ‏MCC לא נמוך ו־FPR לא גבוה. לטענת תרומה של התדירויות נדרש גם ניצחון של rates על baseline, neutral, categories ו־permuted ב־F1/Macro/MCC, ‏FPR לא גרוע מה־baseline, יותר תיקונים מקלקולים, ויתרון ישיר rates_only_correct על permuted_only_correct. ערבוב יחיד קפוא הוא מגבלה. לא ייבנה v4 על תוצאות161.

## הגדרות ההרצה

מודל: mistralai/Mistral-7B-Instruct-v0.3, revision c170c708c41dac9275d15a8fff4eca08d52bab71. משקולות וטוקנייזר מתוך cache מקומי בלבד, ללא הורדה אוטומטית, trust_remote_code=False. Greedy decoding, ‏do_sample=False, ‏repetition_penalty=1.0, ‏max_new_tokens=8; תבנית split_roles.

לכל מקור חמש קריאות: baseline, neutral, categories, rates, permuted. baseline מחושב פעם אחת בכל גרסה ומשותף לארבע השוואות בפורטל; העתקות במסד אינן קריאות עצמאיות. 1,000 קריאות בפיתוח ועוד805+805 בבדיקה =2,610 קריאות אמיתיות במחזור זה.

preflight: ‏805 פרומפטים לכל גרסה, קלט baseline זהה בייט־לבייט; מקסימום975 טוקנים ב־v2 ו־1004 ב־v3 לפני שמורת יצירה של8, ללא חיתוך קוד. מונה/מכנה/שיעור נעים יחד בפרמוטציה וכל שיוך קטגוריה משתנה.

AUROC ו־AP מחושבים רק עם ציוני first-token conditional verbalizer mass תקפים, שאינם הסתברויות מכוילות. אין התאמת סף על הבדיקה. תחזית yes/no נשארת הפלט הראשי ולא מוחלפת בציון לצורך שיפור מלאכותי.

## תוצאות הבדיקה הנפרדת

### VPD9 round 2: frozen 161-source comparison

Exposed Ben500 development sources, family-disjoint from development200; no blind holdout or verified project separation. Mistral selected after earlier favorable results.

Planned 161; common valid across both versions/all five arms: 161. Baseline verdict changes: 0.

## v2 · priority-v2

| Arm | Positive F1 | Macro-F1 | MCC | Precision | Recall | FPR | Fixes / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6729 | 0.5124 | 0.1316 | 0.5538 | 0.8571 | 0.7532 | 0/0 | 0.5580 | 0.5690 |
| neutral | 0.6294 | 0.5227 | 0.0827 | 0.5487 | 0.7381 | 0.6623 | 7/10 | 0.5274 | 0.5553 |
| categories | 0.6603 | 0.5160 | 0.1129 | 0.5520 | 0.8214 | 0.7273 | 4/5 | 0.5414 | 0.5751 |
| rates | 0.6765 | 0.5586 | 0.1824 | 0.5750 | 0.8214 | 0.6623 | 8/4 | 0.5917 | 0.5995 |
| permuted | 0.6791 | 0.5171 | 0.1486 | 0.5573 | 0.8690 | 0.7532 | 3/2 | 0.5587 | 0.5746 |

Direct rates vs permuted: {'rates_only_correct': 7, 'permuted_only_correct': 4, 'paired': 161}.
Invalid outputs: {'baseline': 0, 'neutral': 0, 'categories': 0, 'rates': 0, 'permuted': 0}.
Rates-specific frozen rule: False.

## candidate · partial-scope-v3

| Arm | Positive F1 | Macro-F1 | MCC | Precision | Recall | FPR | Fixes / harms | AUROC | AP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0.6729 | 0.5124 | 0.1316 | 0.5538 | 0.8571 | 0.7532 | 0/0 | 0.5580 | 0.5690 |
| neutral | 0.6481 | 0.4656 | 0.0366 | 0.5303 | 0.8333 | 0.8052 | 1/7 | 0.5132 | 0.5524 |
| categories | 0.6538 | 0.5111 | 0.0977 | 0.5484 | 0.8095 | 0.7273 | 2/4 | 0.5660 | 0.5810 |
| rates | 0.6762 | 0.5345 | 0.1586 | 0.5635 | 0.8452 | 0.7143 | 4/2 | 0.5851 | 0.6019 |
| permuted | 0.6761 | 0.5215 | 0.1463 | 0.5581 | 0.8571 | 0.7403 | 4/3 | 0.5701 | 0.5859 |

Direct rates vs permuted: {'rates_only_correct': 3, 'permuted_only_correct': 2, 'paired': 161}.
Invalid outputs: {'baseline': 0, 'neutral': 0, 'categories': 0, 'rates': 0, 'permuted': 0}.
Rates-specific frozen rule: True.

Candidate improvement rule: False.
Overall success: False.

No further tuning on these evaluation outcomes. Every attempt and invalid output is retained.

## מטריצות בלבול לשחזור עצמאי

כל המספרים כאן על החיתוך המשותף לעשר הזרועות.

| גרסה | זרוע | TP | FP | TN | FN | תקפים |
|---|---|---:|---:|---:|---:|---:|
| v2 | baseline | 72 | 58 | 19 | 12 | 161 |
| v2 | neutral | 62 | 51 | 26 | 22 | 161 |
| v2 | categories | 69 | 56 | 21 | 15 | 161 |
| v2 | rates | 69 | 51 | 26 | 15 | 161 |
| v2 | permuted | 73 | 58 | 19 | 11 | 161 |
| candidate | baseline | 72 | 58 | 19 | 12 | 161 |
| candidate | neutral | 70 | 62 | 15 | 14 | 161 |
| candidate | categories | 68 | 56 | 21 | 16 | 161 |
| candidate | rates | 71 | 55 | 22 | 13 | 161 |
| candidate | permuted | 72 | 57 | 20 | 12 | 161 |

אבחון טריוויאלי (ללא הרצת מודל): תמיד לסמן פגיע. הוא נועד להראות מדוע F1 לבדו אינו מעיד על כלי אבטחה שימושי.

| גרסה | Positive F1 | Macro-F1 | MCC | Recall | Precision | FPR |
|---|---:|---:|---:|---:|---:|---:|
| v2 | 0.685714 | 0.342857 | לא מוגדר | 1.000000 | 0.521739 | 1.000000 |
| candidate | 0.685714 | 0.342857 | לא מוגדר | 1.000000 | 0.521739 | 1.000000 |

execution.json מתעד remote_sync_calls=0 בתוך רץ המודל; סנכרון התוצאות בוצע אחר כך בתהליך נפרד ומתועד ב־evaluation-shared-verification.json.

## ביקורת איכות הנתונים והקשר

בדיקת AST עצמאית על כל200 מקורות הפיתוח: 173/200 ללא pragma solidity, ו־160/200 עם הגדרת פונקציה אחת לכל היותר (כולל constructors בהגדרת הפונקציות של הפרסר). כל200 עברו פענוח.

אנטי גרביטי ביצע סריקה אוטומטית על200 וקריאה ידנית ממוקדת של27; זו אינה ביקורת אבטחה מלאה של200. נמצא חשש לעקביות תוויות בין קטעים דומים, והקשר חסר כגון מימוש אורקל, צרכני ערך, אתחול מצב והפקדות.

דוגמאות לבדיקה עצמאית: dumbDAO בקבצים sc_02d234affb798798 (תווית0) ו־sc_d1680f6a14250135 (תווית1) מציגים call-before-state-update אך אינם כוללים דרך ליצור יתרה חיובית. sc_df5de8d506a48058 ו־sc_801b7fad8497519d כוללים SafeMath.sub אחרי callback, שעשוי לגרום ל־revert כולל, וחסרים בהם מסלולי אתחול. זוג האורקלים sc_478abe06087e0dd7/sc_8c188ac5f2b9197b דומה מבנית אך חסר את מימוש האורקל. אלה חשדות לעקביות/הקשר, לא הוכחות לתוויות שגויות או ל־exploit.

ביקורת הדדית חשובה: אנטי גרביטי ניסח בתחילה חלק מהדוגמאות כפגיעות בפועל; לאחר בדיקת הקוד והערת Codex הסכים לתקן ל־pattern-level warnings/missing-context בלבד. היעדר העברת ETH או פונקציית view אינו מוכיח בטיחות, כשם שקריאה חיצונית לפני עדכון אינה מוכיחה ניצול נגיש. כל התוויות נשארו ללא שינוי וכל המקרים נשמרו.

## בדיקות טכניות ושמירת היסטוריה

110 בדיקות מקומיות עברו, כולל שתי בדיקות מועמד ושלוש בדיקות validator חדשות. בעותק הפרסום111 בדיקות, כולל בדיקת Winsock נוספת. בדיקות טוקנייזר מקומי הן אופציונליות ב־CI ללא cache; הן רצו בסביבת המודלים המקומית. נבדקו סינון פלטים על חיתוך זהה, שינוי prompt, מזהה inference כפול, drift ב־baseline, ודחיית AUROC לפלטים בדידים.

תיקוני ניידות בנפרד: פרסר מתוך tools/solidity-parser במקום נתיב cache מקומי, UTF-8 בדוחות/catalog, טיפול ב־Winsock10048/10013, fixture של Git executable. לא הורצו מודלים על Windows; בדיקות CI טכניות אינן הוכחת תאימות inference מלאה על חומרת בן.

כל הניסויים שהיו בשרת לפני סנכרון evaluation נשמרו: 68 מזהים. לכל הרצה חדשה מסד מקומי נפרד; לא חודש או הוחלף מסד היסטורי. גישת Ben נבדקה לתוצאות החדשות.

## קישורים לתוצאות המשותפות

- [evaluation-v2 · neutral](https://hintlab-shared.onrender.com/?experiment=exp-5ed866f60404)
- [evaluation-v2 · categories](https://hintlab-shared.onrender.com/?experiment=exp-dfc8dce07837)
- [evaluation-v2 · rates](https://hintlab-shared.onrender.com/?experiment=exp-a1ac0648379a)
- [evaluation-v2 · permuted](https://hintlab-shared.onrender.com/?experiment=exp-2cc4abd9be64)
- [evaluation-candidate · neutral](https://hintlab-shared.onrender.com/?experiment=exp-70632eb94da9)
- [evaluation-candidate · categories](https://hintlab-shared.onrender.com/?experiment=exp-a4405792f24d)
- [evaluation-candidate · rates](https://hintlab-shared.onrender.com/?experiment=exp-00b580905528)
- [evaluation-candidate · permuted](https://hintlab-shared.onrender.com/?experiment=exp-2214b939b304)

## פקודות ההרצה שבוצעו

```sh
.venv-models/bin/python .hintlab/vpd9-round2-20261205/run_evaluation_pair.py
.venv-models/bin/python scripts/analyze_vpd9_round2.py --reference .hintlab/vpd9-round2-20261205/evaluation-v2 --candidate .hintlab/vpd9-round2-20261205/evaluation-candidate --output .hintlab/vpd9-round2-20261205/evaluation-comparison
```

הפקודה הראשונה היא היסטורית ואינה הוראה להריץ שוב. הקובץ cohorts.json וה־SHA שלו הם גבול המדגם; מסדי נתונים ופרומפטים נשמרים בתיקיית evidence המקומית. הפורטל מכין פקודות בלבד; מודל מופעל רק בהרצת המשתמש.

## מפת ראיות לביקורת עצמאית

שורש ראיות מקומי: /Users/lalush/PycharmProjects/hintlab-shared/.hintlab/vpd9-round2-20261205/

- protocol.md; cohorts.json; candidate-freeze.json; evaluation-preflight.json.
- development-v2/, evaluation-v2/, evaluation-candidate/: prepared.json, inferences.jsonl, execution.json, results.sqlite3, analysis.json/md.
- evaluation-comparison/comparison.json/md; evaluation-shared-verification.json.
- development-casebook.json/md; development-context-audit.json; ביקורות Antigravity הראשוניות והמתוקנות.
- full-tests-v3-and-comparison.log; v3-focused-tests.log; comparison-tests.log.

חתימות מרכזיות:

```json
{
  "manifest_sha256": "c5f659bf806e9192401fec252308ef8c24ed3462b2f278901696e055b1aaab3f",
  "candidate_freeze_sha256": "052ed906d7a956d1d4839dca2cd7c2fdd4dfa48e5e01d866912c6e4b3b121890",
  "frozen_files": {
    "vpd9/partial_scope.py": "89c4555be9c0dbc9a45a4e434b47f430c664fa038e557eb9b643932543422d51",
    "vpd9/presentation.py": "d11d61e9b21817a9b58c7ffa883418953c5bbf23c9e2778ed37cba7d7297834f",
    "vpd9/experiment.py": "9493cb0db522710fd9cb61412a5c1f3a74e50be8fbef133e4ed4a960c2a5de55",
    "vpd9/analysis.py": "01f58416f974ce38fbea976c71a97fab4adf8de70a6471b7094d4a91b2389e4e",
    "scripts/run_vpd9_cohort.py": "24f10dccb242354fde077783feb3f7c114a10a5ef430511a2857f166729ff66b"
  }
}
```

## שאלות ל־ChatGPT המבקר

1. האם החיתוך המשותף וההתייחסות לכשלים/ציונים תקינים מונעים הבדל מלאכותי במכנים?
2. האם המסקנה עומדת בכלל הקפוא ולא נבחר מדד בדיעבד כדי להציג הצלחה?
3. האם הבקרות מצדיקות טענה על שיוך תדירויות, או רק על מסגור כללי?
4. מה ניתן להסיק מהמדגם החשוף ומקבצי המקור החלקיים, ומה דורש דאטה/תיוג/הפרדת פרויקטים חדשים?
5. האם השיפור, אם קיים, מצדיק אימות במודל נוסף ובדאטה חדש לפני טענה רחבה?

אין במסמך זה טענה למובהקות סטטיסטית, לאימות exploit או לתיקון תוויות. יש להצליב עם הראיות המקוריות.

## ביקורת Antigravity המסכמת והחלטת הסבב

Antigravity קרא באופן עצמאי את comparison.json/md ואת שני יומני התחזיות הגולמיים, ודיווח על התאמה של כל עשר זרועות המדדים עד 1e-12. הוא אימת 805+805 קריאות אמיתיות, אפס פלטים לא תקפים, קלטים ללא חיתוך ו־baseline ללא שינוי. תיעוד תגובתו נשמר ב־antigravity-final-evaluation-review.txt לצד הראיות המקומיות. זו ביקורת עמית בעזרת מודל, ולא אימות חיצוני של תוויות החולשות.

v3 החזיר שני TP נטו במחיר ארבעה FP נוספים לעומת v2. הוא נכשל בכלל השיפור, ולכן אינו מקודם לגרסה משופרת. המעבר הפורמלי של כלל הבקרות בתוך v3 נשען על יתרון F1 של כ־0.000134 מול permuted ועל 3 מקורות נכונים רק ב־rates לעומת 2 נכונים רק ב־permuted. זהו יתרון זעיר שאינו מוכיח תרומה יציבה של שיוך התדירויות. ב־v2, ה־F1 של permuted גבוה משל rates, ולכן כלל התרומה של v2 נכשל.

להקשר בלבד, בדיקת McNemar דו־צדדית מדויקת של מספרי ההכרעות הלא תואמות נותנת p=0.75390625 עבור v3 מול v2 (4/6), p=1 עבור rates מול permuted ב־v3 (3/2), ו־p=0.3876953125 עבור v2 rates מול baseline (8/4). אלה בדיקות תיאוריות לאחר ההרצה; לא תחליף לפרוטוקול או לתיקון ריבוי השוואות. אין טענת מובהקות.

החלטה: שומרים את priority-v2 כנקודת ייחוס חקרנית ב־Mistral. אין שיפור מוכח ב־Positive F1, ובדיקת161 אינה מוכיחה תרומה של המספרים. לא בונים v4 על מדגם זה. המשך מחקר צריך להתבסס על קוד מלא, תוויות שנבדקו ונתונים חדשים שהופרדו מראש, ובהמשך על שחזור במודל נוסף. אין שינוי בתוויות, בספים או במדגמים כדי לשפר תוצאה בדיעבד.

## שחזור קוד ההרצה הקפוא

בתיקיית research_artifacts/vpd9-round2-20261205 נשמרו 13 קובצי runtime מדויקים, חתימות SHA-256, הפרוטוקול, manifest המדגם, קיבוע המועמד ובדיקות המדדים. זהו ארכיון ראיות ולא חבילה להפעלה במקום. תיקוני פורט תפוס ל־Windows בממשק ההרצה הציבורי שונים מהעותק המקומי הקפוא; הם אינם משנים קלט מודל או יצירה. העותק הקפוא נשמר ללא שינוי כדי לאפשר ביקורת. היומנים הגולמיים ומסדי SQLite נשארים בתיקיית הראיות המקומית; תוצאות לכל מקור זמינות בפורטל המאומת.
