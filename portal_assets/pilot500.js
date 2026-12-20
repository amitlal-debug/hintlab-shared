'use strict';
(()=>{
 const el=id=>document.getElementById(id);
 const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const pct=x=>x==null?'—':(100*x).toFixed(1)+'%';
 const num=(x,d=2)=>x==null?'—':Number(x).toFixed(d);
 let data;
 function comparison(){
  const metric=el('metric').value;
  el('comparison').innerHTML=data.groups.map(group=>`<div class="comparison-row"><strong class="model-name">${esc(group.name)}</strong><div>${['B','C'].map(state=>{const v=group.states[state][metric];return `<div class="series"><strong>${state}</strong><div class="track"><div class="bar ${state.toLowerCase()}" style="width:${Math.max(0,Math.min(100,100*(v.mean||0)))}%"></div></div><span class="series-value">${pct(v.mean)} ± ${pct(v.sd)}</span></div>`}).join('')}</div></div>`).join('');
  el('comparison-note').textContent=(metric==='fpr'?'ב־FPR נמוך יותר עדיף, אך אפס התרעות אינו הישג כשגם אין זיהוי פגיעויות. ':'')+'הברים בסולם 0–100%. מוצגים ממוצע וסטיית תקן בין שלושה seeds, ללא טענת מובהקות.'+(metric==='strict_accuracy'?' קו הייחוס של ״תמיד לא פגיע״ הוא 69%.':'');
 }
 function filtered(){return data.runs.filter(r=>(el('model').value==='all'||r.model===el('model').value)&&(el('state').value==='all'||r.state===el('state').value)&&(el('seed').value==='all'||String(r.seed)===el('seed').value));}
 function runs(){
  const values=filtered();
  el('runs-caption').textContent=`${values.length} מתוך 24 הרצות · בכל הרצה 500 Train ו־100 Dev`;
  el('runs').innerHTML=values.map(r=>`<tr><td><span class="run-model">${esc(r.model_name)}</span><small>${r.state} · seed ${r.seed}</small></td><td class="number">${pct(r.metrics.strict_accuracy)}</td><td class="number">${num(r.metrics.macro_f1,3)}</td><td class="number">${r.metrics.tp} / 31</td><td class="number">${r.metrics.fp} / 69</td><td class="number">${num(r.metrics.mcc,3)}</td><td class="number">${num(r.training_seconds/60,1)}</td><td class="number">${num(r.peak_gpu_gib)}</td><td><button type="button" data-run="${esc(r.run_id)}">100 תשובות</button></td></tr>`).join('');
 }
 function predictions(id){
  const run=data.runs.find(r=>r.run_id===id);if(!run)return;
  el('predictions-heading').textContent=`${run.model_name} · ${run.state} · seed ${run.seed}`;
  const verdict=v=>v==null?'פלט לא תקין':v===1?'פגיע':'לא פגיע';
  el('predictions').innerHTML=run.predictions.map(p=>`<tr><td class="code">${esc(p.id)}</td><td>${verdict(p.truth)}</td><td>${verdict(p.prediction)}</td><td class="code">${esc(p.output)}</td></tr>`).join('');
  el('predictions-panel').hidden=false;el('predictions-panel').scrollIntoView({behavior:'smooth',block:'start'});
 }
 function downloadCSV(){
  const fields=['run_id','model','state','seed','contract_id','truth','prediction','output'];
  const cell=value=>'"'+String(value??'').replace(/^[=+@\-]/,"'$&").replace(/"/g,'""')+'"';
  const values=data.runs.flatMap(r=>r.predictions.map(p=>[r.run_id,r.model_name,r.state,r.seed,p.id,p.truth,p.prediction,p.output]));
  const blob=new Blob(['\ufeff'+[fields,...values].map(row=>row.map(cell).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
  const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download='hintlab-pilot500-2400-predictions.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
 }
 async function start(){
  try{
   const response=await fetch('/api/pilot500');
   if(response.status===401){location.assign('/login');return;}
   if(!response.ok)throw new Error('לא ניתן לטעון כרגע את התוצאות המאומתות. נסו לרענן.');
   data=await response.json();
   if(data.schema!=='hintlab-training-pilot-v1'||data.completed_runs!==24||data.prediction_count!==2400||data.runs.length!==24)throw new Error('מבנה התוצאות אינו תקין.');
   el('completion').textContent='24 / 24 הושלמו · Slurm 0:0';
   el('main-finding').textContent=`בכל ${data.findings.C_all_clean_runs} הרצות C התקבלו 100 תשובות ״לא פגיע״. במדגם יש ${data.dev_labels.non_vulnerable} תוויות ״לא פגיע״ ו־${data.dev_labels.vulnerable} תוויות ״פגיע״: לכן דיוק של ${pct(data.always_clean_reference.strict_accuracy)} שווה כאן לכלל הטריוויאלי ״תמיד לא פגיע״. גם ב־B זוהו מעט מאוד פגיעים.`;
   el('model').innerHTML+=[...data.models].map(m=>`<option value="${esc(m.key)}">${esc(m.name)}</option>`).join('');
   el('resources').innerHTML=`<div><strong>${num(data.findings.total_training_seconds/3600)}</strong><span>שעות אימון נטו, סכום 24 הרצות</span></div><div><strong>${num(data.findings.total_allocated_gpu_seconds/3600)}</strong><span>שעות GPU מוקצות למשימות האימון</span></div><div><strong>${num(data.findings.max_gpu_gib)} GiB</strong><span>שיא זיכרון GPU מוקצה ב־PyTorch</span></div>`;
   el('protocol-details').innerHTML=`<p>epoch אחד · QLoRA NF4 double + BF16 · LoRA r16 / alpha32 / dropout0.05 · batch1 / accumulation8 · learning rate 2e-4 · 63 עדכונים בכל אימון · Qwen3 thinking כבוי.</p><p>מנועי רמזים: SmartBERT, Structure/Value-flow, ContrastiveFoil. כיסוי פעיל ב־Dev: SmartBERT ${pct(data.selection.dev_activation.smartbert)}, Structure ${pct(data.selection.dev_activation.structure)}, Foil ${pct(data.selection.dev_activation.foil)}. משקלי C נקבעו מהכיסוי הזה, בהתניה ברמזים הזמינים לחוזה.</p><p>מספרי הרמזים בפועל בכל seed (זהים בארבעת המודלים):</p><pre>${esc(JSON.stringify(data.selection.C_hint_counts_per_seed,null,2))}</pre><p>כל ${data.prediction_count.toLocaleString()} תשובות ה־Dev תקינות לפענוח. תקרת הקלט לא בודקת התנהגות על חוזים ארוכים יותר.</p>`;
   el('integrity').textContent='Snapshot SHA256: '+data.snapshot_sha256+' · תוצאות שמורות ומאומתות, ללא הרצות חדשות מהפורטל.';
   el('metric').addEventListener('change',comparison);
   ['model','state','seed'].forEach(id=>el(id).addEventListener('change',runs));
   el('runs').addEventListener('click',event=>{const b=event.target.closest('[data-run]');if(b)predictions(b.dataset.run);});
   el('close-predictions').addEventListener('click',()=>{el('predictions-panel').hidden=true;});
   el('download-csv').addEventListener('click',downloadCSV);
   comparison();runs();el('content').hidden=false;
  }catch(error){el('completion').textContent='טעינת התוצאות נכשלה';el('load-error').hidden=false;el('load-error').textContent=error.message;}
 }
 start();
})();
