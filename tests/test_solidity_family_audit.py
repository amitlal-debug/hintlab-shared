import json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def normalize(*sources):
 p=subprocess.run(['node',str(ROOT/'scripts/normalize_solidity_families.cjs')],input=json.dumps([{'id':str(i),'source':s} for i,s in enumerate(sources)]),text=True,capture_output=True,check=True)
 return json.loads(p.stdout)
class FamilyTests(unittest.TestCase):
 def test_local_renaming_matches_but_literals_and_operations_do_not(self):
  a='contract C { function f(uint x) public pure returns(uint){ return x+1; } }'
  b='contract C { /* x ignored */ function f(uint y) public pure returns(uint){ return y + 1; } }'
  out=normalize(a,b,a.replace('+1','-1'),a.replace('+1','+2'))
  self.assertEqual(out[0]['normalized_sha256'],out[1]['normalized_sha256'])
  self.assertEqual(len({x['normalized_sha256'] for x in out}),3)
 def test_external_selectors_and_string_contents_are_preserved(self):
  a='contract C { function f(address x) public { x.call("owner"); } }'
  out=normalize(a,a.replace('.call(','.delegatecall('),a.replace('"owner"','"other"'))
  self.assertEqual(len({x['normalized_sha256'] for x in out}),3)
 def test_unsupported_names_are_not_blindly_alpha_renamed(self):
  a='contract C is Base { function f(uint x) public { consume(x); } }'
  out=normalize(a,a.replace('uint x','uint y').replace('consume(x)','consume(y)'))
  self.assertEqual(out[0]['mode'],'ast_identity');self.assertNotEqual(out[0]['normalized_sha256'],out[1]['normalized_sha256'])
if __name__=='__main__':unittest.main()
