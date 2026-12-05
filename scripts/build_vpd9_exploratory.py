"""Build a new separate exploratory dictionary from existing local audits."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from vpd9.exploratory import build, digest_file

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence',type=Path,required=True)
    p.add_argument('--references',type=Path,required=True)
    p.add_argument('--preregistration',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    data=build(a.evidence,a.references,a.output,a.preregistration)
    print(json.dumps({'counts':data['counts'],'dictionary_sha256':digest_file(a.output/'dictionary.json')},indent=2))
