'use strict';
// Loaded only by the authenticated shared service; the original local portal
// continues to use its original text and command behavior.
(async () => {
  const response = await fetch('/api/me', {cache: 'no-store'});
  if (!response.ok) { location.assign('/login'); return; }
  const identity = await response.json();
  document.title = 'HintLab — פורטל מחקר משותף';
  const banner = document.createElement('div');
  banner.dir = 'rtl';
  banner.style.cssText = 'padding:12px 20px;background:#17223d;color:#fff;display:flex;gap:16px;align-items:center;flex-wrap:wrap;font:16px system-ui';
  const label = document.createElement('span');
  label.textContent = `מחובר/ת בתור ${identity.username} · הנתונים משותפים לצוות`;
  const help = document.createElement('a');
  help.href = '/docs/TEAM_SETUP.md'; help.target = '_blank'; help.rel = 'noopener';
  help.textContent = 'התקנה במחשב נוסף וסנכרון הרצות'; help.style.color = '#c9d5ff';
  const form = document.createElement('form');
  form.method = 'post'; form.action = '/logout';
  const button = document.createElement('button');
  button.textContent = 'יציאה'; button.type = 'submit';
  button.style.cssText = 'font:inherit;padding:6px 12px;border-radius:6px;cursor:pointer';
  form.append(button); banner.append(label, help, form); document.body.prepend(banner);
  if (identity.temporary) {
    const warning = document.createElement('p');
    warning.textContent = 'סביבת בדיקה זמנית: ייתכן איפוס נתונים בשרת. העותק המקומי בכל מחשב הוא המקור לשחזור.';
    warning.style.cssText = 'margin:0;padding:12px 20px;background:#fff1ce;color:#654600;font:16px system-ui';
    banner.after(warning);
  }
  const originalBuild = buildCommand;
  buildCommand = function () {
    const result = originalBuild();
    if (!result) return result;
    return result.replace("cd '.'\n.venv-models/bin/python scripts/", 'python scripts/').replace("cd '.'\n.venv/bin/python experiment_runner.py", 'python shared_runner.py').replace("cd '.'\n.venv/bin/python scripts/", 'python scripts/');
  };
  connection = function () {
    if (setup.hints.length === 1 && setup.hints[0] === '9') return experimentSetup();
    return experimentSetup() + `<section class="rp-panel"><h2>הרצה במחשב שלך, תוצאות משותפות</h2><p>תחילה מתקינים ומגדירים את הסנכרון לפי <a href="/docs/TEAM_SETUP.md" target="_blank" rel="noopener">מדריך הצוות</a>. לאחר מכן מפעילים את הפקודה בתיקיית העותק שלך. אין צורך להשאיר פורטל מקומי פועל.</p><pre dir="ltr">python shared_runner.py --models 1 --metadata 1 --num-contracts 20</pre><p><strong>רמז 1 (SmartBERT):</strong> נטען אוטומטית מהמודל המאומן ב־<code dir="ltr">trained_smartbert/</code> (רב־תווית: <code dir="ltr">clean</code> + 11 סוגי חולשות; ללא <code dir="ltr">TIMESTAMP_DEPENDENCE</code> ו־<code dir="ltr">UNBOUNDED_LOOP_DOS</code>). ודאו שהורדתם את המשקולות (כ־249 MB) באמצעות <code dir="ltr">git lfs pull</code>.</p><p>כל תחזית נשמרת קודם במחשב שלך. תוצאות חדשות נשלחות לענן בזמן ההרצה, וכל חברי הצוות רואים אותן כאן. ניתוק אינו עוצר את הניסוי; אפשר לסנכרן שוב לאחר החיבור.</p><p>להדגמה ללא קריאות למודל: <code dir="ltr">python shared_runner.py --demo</code></p></section>`;
  };
  helpView = function () {
    return `<section class="rp-panel"><h2>עבודה משותפת ב־HintLab</h2><ol><li>מקבלים את ההזמנה למאגר החדש, משכפלים אותו לתיקייה נפרדת ומריצים <code dir="ltr">git lfs pull</code> להורדת משקולות SmartBERT המאומן (כ־249 MB).</li><li>בודקים הדגמה מקומית ללא מודלים, ואז מגדירים אסימון סנכרון אישי.</li><li>מריצים במחשב שלכם עם <code dir="ltr">python shared_runner.py</code>. התוצאות המקומיות נשלחות לכאן.</li></ol><p><a href="/docs/TEAM_SETUP.md" target="_blank" rel="noopener">המדריך המלא לצוות: Windows, Mac, התקנות, סנכרון והתאוששות</a></p><p>ניסויים אמיתיים דורשים חומרה ומפתחות API מתאימים במחשב המריץ. הפורטל אינו מפעיל מודלים מרחוק ואינו מתקין אותם.</p></section>`;
  };
  const originalRender = render;
  render = function () {
    originalRender();
    const strip = root.querySelector('.rp-demo');
    if (strip && !data?.config.demo) {
      strip.replaceChildren(document.createTextNode('HintLab משותף · תוצאות ממחשבי הצוות'));
    }
    const project = root.querySelector('.rp-project');
    if (project) { project.replaceChildren(document.createTextNode('סביבת מחקר משותפת · רענון כל 5 שניות')); }
    const header = root.querySelector('.rp-header p');
    if (header && state.view === 'overview') header.textContent = 'מדדים מתוצאות שסונכרנו ממחשבי הצוות';
    root.querySelectorAll('pre').forEach(block => {
      if (block.textContent.startsWith('python experiment_runner.py --resume ')) block.textContent = block.textContent.replace('experiment_runner.py','shared_runner.py');
    });
  };
  render();
})().catch(() => { location.assign('/login'); });
