from pathlib import Path
from bs4 import BeautifulSoup
import re,hashlib,json,csv,requests,concurrent.futures,argparse,uuid
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description='Conservative provenance/token screen; does not prove source independence.')
p.add_argument('--archive',type=Path,required=True,help='Downloaded report archive containing raw/audit-001.html etc.')
p.add_argument('--output',type=Path,required=True)
a=p.parse_args();archive=a.archive;out=a.output
out.mkdir(parents=True,exist_ok=False)
cat=json.loads((root/'knowledge/audit_dictionary/catalog.json').read_text())['entries']
urls={}
for e in cat:
 s=BeautifulSoup((archive/'raw'/f'{e["id"].lower()}.html').read_bytes(),'html.parser')
 norm=lambda t:re.sub(r'[^a-z0-9]+',' ',t.lower()).strip()
 heading=next(n for n in s.find_all(['h2','h3','h4','p'])if norm(n.get_text(' ',strip=True))==norm(e['source']['finding_heading']))
 level=int(heading.name[1])if heading.name.startswith('h')else 3
 found=[]
 for node in heading.next_elements:
  if getattr(node,'name',None)and re.fullmatch('h[1-6]',node.name)and int(node.name[1])<=level:break
  if getattr(node,'name',None)=='a':
   url=node.get('href','')
   if 'github.com/'in url and '/blob/'in url and '.sol'in url:found.append(url)
 urls[e['id']]=sorted(set(found))
def get(url):
 raw=url.split('#')[0].replace('https://github.com/','https://raw.githubusercontent.com/').replace('/blob/','/')
 r=requests.get(raw,timeout=35)
 if r.status_code!=200:return {'url':url,'status':r.status_code}
 content=r.text
 # Compare the cited line span, retaining full source separately for provenance.
 anchor=re.search(r'#L(\d+)(?:-L(\d+))?',url)
 snippet=content
 if anchor:
  start=int(anchor[1]);end=int(anchor[2]or anchor[1]);snippet='\n'.join(content.splitlines()[start-1:end])
 key=hashlib.sha256(url.encode()).hexdigest()[:16]
 (out/(key+'.sol')).write_text(content)
 return {'url':url,'status':200,'path':str(out/(key+'.sol')),'sha256':hashlib.sha256(r.content).hexdigest(),'snippet':snippet,'code':content}
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 downloads=list(pool.map(get,sorted(set(u for us in urls.values()for u in us))))
byurl={r['url']:r for r in downloads}
def tokens(code):
 code=re.sub(r'//[^\n]*|/\*[\s\S]*?\*/',' ',code)
 return re.findall(r'[A-Za-z_$][\w$]*|\d+|[^\s]',code)
def shingles(code):
 t=tokens(code);return {tuple(t[i:i+7])for i in range(max(0,len(t)-6))}
with (root/'datasets/ben500/dataset.csv').open()as f:
 rows=[{k:r.get(k,'')for k in ['contract_file','source_files']}for r in csv.DictReader(f)]
original=[]
for row in rows:
 code=(root/'datasets/ben500/contracts'/row['contract_file']).read_text()
 names=re.findall(r'\bcontract\s+([A-Za-z_$][\w$]*)',code)
 original.append({'contract_name':' '.join(names),'source_files':row['source_files'],'contract_code':code})
project_aliases={'AUDIT-001':['across','erc7683orderdepositorexternal'],'AUDIT-002':['ribbon','ribbonthetavault'],'AUDIT-003':['across','swaphandler','sponsoredcctp'],'AUDIT-004':['balancer','bpool','bnum'],'AUDIT-005':['openoracle','delfiprice']}
entries=[]
for e in cat:
 matches=[];aliases=project_aliases[e['id']]
 for row in original:
  metadata=(row['contract_name']+' '+row['source_files']).lower()
  if any(alias in metadata for alias in aliases):matches.append({'reason':'project_or_contract_provenance_marker','name':row['contract_name']})
 for url in urls[e['id']]:
  record=byurl[url]
  if record['status']!=200:continue
  ref=shingles(record['snippet'])
  if len(ref)<12:continue
  for row in rows:
   code=(root/'datasets/ben500/contracts'/row['contract_file']).read_text();target=shingles(code)
   if len(target)<12:continue
   # Both directions identify containment, allowing snippets shorter than targets.
   score=len(ref&target)/min(len(ref),len(target))
   if score>=.65:matches.append({'reason':'candidate_7token_containment','file':row['contract_file'],'score':score,'reference_url':url})
 entries.append({'entry_id':e['id'],'reference_links':urls[e['id']],'downloaded':sum(byurl[u]['status']==200 for u in urls[e['id']]),'candidate_overlaps':matches,'eligible_for_development_pilot':not matches and sum(byurl[u]['status']==200 for u in urls[e['id']])>0})
report={'version':'source-screen-v1','method':'All Ben500 source metadata screened for explicit project/contract provenance markers; 7-token containment >=0.65 on cited code fragments with >=12 shingles. This conservative screen does not prove absence of family overlap or training contamination. Labels never used.','dataset_count':len(rows),'ben500_csv_sha256':hashlib.sha256((root/'datasets/ben500/dataset.csv').read_bytes()).hexdigest(),'source_urls':urls,'downloads':[{k:v for k,v in r.items()if k not in('snippet','code')}for r in downloads],'entries':entries,'allowed_entry_ids':[e['entry_id']for e in entries if e['eligible_for_development_pilot']],'status':'screened_development_only_not_a_blind_test'}
(out/'overlap-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'downloads':len(downloads),'successful':sum(r['status']==200 for r in downloads),'eligible':report['allowed_entry_ids']},ensure_ascii=False))
