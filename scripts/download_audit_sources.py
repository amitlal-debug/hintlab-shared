"""Download explicitly listed public reports; extract the cited finding for each dictionary entry."""
import concurrent.futures, hashlib, json, re, argparse
from pathlib import Path
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup

PROJECT=Path(__file__).resolve().parents[1]
ROOT=None

def normalized(text):
    return re.sub(r'[^a-z0-9]+',' ',text.lower()).strip()

def download(entry):
    source=entry['source']; key=entry['id'].lower()
    response=requests.get(source['url'],timeout=45,headers={'User-Agent':'HintLab-Research/0.1 (public report archival)'})
    response.raise_for_status()
    if 'html' not in response.headers.get('Content-Type',''):
        raise ValueError('Expected HTML report')
    raw=ROOT/'raw'/f'{key}.html'
    raw.write_bytes(response.content)
    soup=BeautifulSoup(response.content,'html.parser')
    expected=normalized(source['finding_heading'])
    heading=next((h for h in soup.find_all(re.compile(r'^h[1-6]$')) if normalized(h.get_text(' ',strip=True))==expected),None)
    if heading is None:
        heading=next((h for h in soup.find_all('p') if normalized(h.get_text(' ',strip=True))==expected),None)
    if heading is None:
        raise ValueError(f'Finding heading missing for {key}')
    level=int(heading.name[1]) if heading.name.startswith('h') else 3
    blocks=[]; seen=set()
    for node in heading.next_elements:
        if getattr(node,'name',None) and re.fullmatch(r'h[1-6]',node.name) and int(node.name[1])<=level:
            break
        if getattr(node,'name',None) in ('p','li','pre'):
            # Keep the report's text in a local research archive; do not execute remote markup.
            if any(id(parent) in seen for parent in node.parents):
                continue
            text=node.get_text(' ',strip=True)
            if text:
                blocks.append(text);seen.add(id(node))
    text=heading.get_text(' ',strip=True)+'\n\n'+'\n\n'.join(blocks)
    if len(text)<150:
        raise ValueError(f'Empty or incomplete extraction: {key}')
    txt=ROOT/'findings'/f'{key}.txt';txt.write_text(text+'\n')
    return {'entry_id':entry['id'],'title':source['title'],'url':source['url'],'resolved_url':response.url,'finding_heading':source['finding_heading'],'retrieved_at_utc':datetime.now(timezone.utc).isoformat(),'raw_path':str(raw.relative_to(ROOT)),'raw_sha256':hashlib.sha256(response.content).hexdigest(),'finding_path':str(txt.relative_to(ROOT)),'finding_sha256':hashlib.sha256(txt.read_bytes()).hexdigest(),'finding_characters':len(text),'finding_text':text}

def main():
    global ROOT
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();ROOT=a.output.resolve();ROOT.mkdir(parents=True,exist_ok=False)
    for name in ['raw','findings']:(ROOT/name).mkdir(exist_ok=True)
    dictionary=PROJECT/'knowledge/audit_dictionary/catalog.json'
    entries=json.loads(dictionary.read_text())['entries']
    # The input list is an allowlist, not an unrestricted crawler.
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        records=list(pool.map(download,entries))
    corpus={'version':'local-audit-corpus-0.1','dictionary_sha256':hashlib.sha256(dictionary.read_bytes()).hexdigest(),'method':'Five public HTML reports downloaded and exact cited heading sections extracted. Local research archive; remote scripts never executed.','source_diversity':'All reports from OpenZeppelin.','evaluation_overlap_status':'not_checked','records':records}
    (ROOT/'corpus.json').write_text(json.dumps(corpus,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'downloaded_reports':len(records),'findings':len(records),'raw_bytes':sum((ROOT/r['raw_path']).stat().st_size for r in records),'finding_characters':[r['finding_characters'] for r in records]},ensure_ascii=False))

if __name__=='__main__': main()
