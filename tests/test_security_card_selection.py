import hashlib
import unittest
import hinter
from security_knowledge import validate_security_card, SECURITY_KNOWLEDGE_VERSION

class CardSelectionTests(unittest.TestCase):
    def test_explicit_card_is_independent_of_source_and_does_not_change_default(self):
        text='Check reachable actions and enforced safeguards.'
        card={'version':'test-card-v2','content':text,'sha256':hashlib.sha256(text.encode()).hexdigest()}
        a=hinter.generate_hints('contract A{}',4,security_card=card)
        b=hinter.generate_hints('contract B{}',4,security_card=card)
        self.assertEqual(a,b)
        a['fixed_security_knowledge']['content']='caller mutation'
        self.assertEqual(b['fixed_security_knowledge'],card)
        self.assertEqual(hinter.generate_hints('',4)['fixed_security_knowledge']['version'],SECURITY_KNOWLEDGE_VERSION)
        with self.assertRaisesRegex(ValueError,'checksum'):
            validate_security_card({**card,'content':text+'tampered'})
