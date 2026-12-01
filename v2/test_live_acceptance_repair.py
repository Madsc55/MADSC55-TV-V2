import unittest
from v2.restore_discovery_queue import tagged

class LiveAcceptanceRepairTests(unittest.TestCase):
    def test_group_merge_tags_preserve_queue(self):
        for tag in ('[stage2-unified-live]', '[group1-live-acceptance]', '[group2-live-acceptance]'):
            self.assertTrue(tagged({'display_title':'merge '+tag}))
            self.assertTrue(tagged({'display_title':'merge','head_commit':{'message':tag}}))
        self.assertFalse(tagged({'display_title':'ordinary merge'}))
