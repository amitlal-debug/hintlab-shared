"""Routing counterexamples and input-isolation checks; no model calls."""
import json,unittest
import audit_dictionary as ad

class AuditDictionaryTests(unittest.TestCase):
    def routed(self,source):
        return {x['entry_id']for x in ad.candidates(ad.extract(source))}

    def test_eth_transfer_is_not_token_transfer(self):
        self.assertEqual(self.routed('contract C {function pay(address payable t,uint a) external {t.transfer(a);}}'),set())
        source='interface T {function transfer(address,uint)external returns(bool);} contract C {function p(T t,address a,uint n) external {t.transfer(a,n);}}'
        self.assertEqual(self.routed(source),{'AUDIT-003'})

    def test_time_division_and_comment_bait_do_not_retrieve_rounding(self):
        source='contract RoundingPool { /* reentrancy transfer median */ function price() external view returns(uint){return block.timestamp / 86400;} }'
        self.assertEqual(self.routed(source),set())

    def test_protected_and_unprotected_interactions_both_get_review_criteria(self):
        for body in ['(bool ok,)=msg.sender.call{value:a}("");require(ok);b[msg.sender]-=a;', 'b[msg.sender]-=a;(bool ok,)=msg.sender.call{value:a}("");require(ok);']:
            source='contract C {mapping(address=>uint) b;function w(uint a)external {'+body+'}}'
            extraction=ad.extract(source)
            self.assertIn('AUDIT-002',{r['entry_id']for r in ad.candidates(extraction)})
            target,control=ad.generate(source,extraction,lambda s:len(s.split()))
            self.assertNotEqual(target['audit']['selected_entry_id'],control['audit']['selected_entry_id'])
            self.assertEqual(set(target['metadata']),{ad.ENGINE})
            self.assertNotIn('source_range_utf8',json.dumps(target['metadata']))

    def test_parse_failure_and_budget_failure_abstain_in_both_arms(self):
        source='contract C {function f()external {'
        for bundle in ad.generate(source,ad.extract(source),len):self.assertEqual(bundle['metadata'],{})
        source='contract C {address t;function set(address a)external {t=a;}}'
        for bundle in ad.generate(source,ad.extract(source),len,budget=1):
            self.assertEqual(bundle['metadata'],{})
            self.assertEqual(bundle['audit']['status'],'unavailable_over_budget')

    def test_source_screen_exclusion_is_enforced(self):
        source='contract C {address t;function set(address a)external {t=a;}}'
        self.assertEqual(ad.candidates(ad.extract(source),allowed_ids={'AUDIT-002'}),[])

    def test_constructor_assignment_is_not_an_external_setter(self):
        for source in ['contract C {address owner;constructor(){owner=msg.sender;}}',
                       'contract C {address owner;function C()public {owner=msg.sender;}}']:
            self.assertEqual(self.routed(source),set())

if __name__=='__main__':unittest.main()
