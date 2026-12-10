"""User-operated, separate exploratory VPD9 pilot; default prepares only."""
import argparse
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from vpd9.core import FrozenConfig
from vpd9.exploratory import load_exploratory
from vpd9.experiment import LOCAL_MODELS, development_records, prepare_exploratory, execute


def bind_result_server(database, preferred_port):
    """Bind atomically; an existing result portal must not block a new run."""
    import errno
    from http.server import ThreadingHTTPServer
    from portal import make_handler
    handler = make_handler(Path(database).resolve())
    try:
        return ThreadingHTTPServer(('127.0.0.1', preferred_port), handler)
    except OSError as exc:
        if (exc.errno != errno.EADDRINUSE and getattr(exc, 'winerror', None) not in (10048, 10013)) or preferred_port == 0:
            raise
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        print(f'Port {preferred_port} is occupied; previous portal preserved. '
              f'Using port {server.server_port}.', flush=True)
        return server


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dictionary',type=Path,required=True)
    p.add_argument('--dictionary-sha256',required=True)
    p.add_argument('--presentation', choices=('v1','priority-v2','partial-scope-v3'), default='v1', help='Frozen presentation candidate; original v1 remains the default')
    p.add_argument('--model',type=int,choices=LOCAL_MODELS,default=2)
    p.add_argument('--dataset',choices=['dev250','ben500','all','zenodo_defi','all_datasets'],default='dev250')
    p.add_argument('--revision',default=None)
    p.add_argument('--num-contracts',type=int,default=100)
    p.add_argument('--seed',type=int,default=20261205)
    p.add_argument('--output',type=Path)
    p.add_argument('--execute',action='store_true',help='User explicitly starts local inference; default is preparation only')
    p.add_argument('--portal-port',type=int,help='Preferred localhost result port; use a free port if occupied (0 selects automatically)')
    a=p.parse_args()
    if a.portal_port is not None and a.portal_port != 0 and not 1024 <= a.portal_port <= 65535:
        p.error('Portal port must be 0 (automatic) or in 1024..65535')
    cfg=FrozenConfig(str(a.dictionary.resolve()),a.dictionary_sha256,'mythril',seed=a.seed)
    load_exploratory(cfg)  # Before tokenizer/weights; strict verified loader remains independent.
    prepared=prepare_exploratory(development_records(a.num_contracts,a.seed,dataset=a.dataset),cfg,a.model,a.revision,presentation=a.presentation)
    output=a.output or ROOT/'.hintlab'/('vpd9-exploratory-run-'+uuid.uuid4().hex[:12])
    if not a.execute:
        output.mkdir(parents=True,exist_ok=False)
        (output/'prepared.json').write_text(json.dumps(prepared,ensure_ascii=False,indent=2)+'\n')
        print('Complete prompts prepared; no model weights loaded. Output:',output)
        return
    result=execute(prepared,output,user_requested_execution=True)
    print(json.dumps(result,indent=2))
    print('Descriptive metrics:',output/'analysis.md')
    if a.portal_port is not None:
        server=bind_result_server(result['database'],a.portal_port)
        print(f'HintLab local portal: http://127.0.0.1:{server.server_port}/\n'
              f'Database: {result["database"]}\n'
              'Ctrl+C stops the portal; saved results remain.',flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()


if __name__=='__main__':main()
