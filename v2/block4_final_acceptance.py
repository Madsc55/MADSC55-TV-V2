"""Offline cross-block acceptance suite; never probes or edits production."""
import unittest
from v2.test_block2_owner_integration import Block2Tests
from v2.test_block2_archive_proposal import ArchiveProposalTests
from v2.test_block2_metadata_commands import MetadataCommandTests
from v2.test_block2_category_archive import CategoryArchiveTests
from v2.test_block2_dedup_transaction import DedupTransactionTests
from v2.test_block2_hourly_checkpoint import HourlyCheckpointTests
from v2.test_block3_turkic_admission import TurkicAdmissionTests
from v2.test_block3_quality_promotion import QualityPromotionTests
from v2.test_block3_publication import PublicationTests
from v2.test_block3_live_connections import LiveConnectionsTests
from v2.test_block3_publish_transaction import PublicationTransactionTests
from v2.test_block4_media_guard import MediaGuardTests
from v2.test_block4_archive_restore import RestoreAcceptanceTests

def suite():
    loader=unittest.TestLoader()
    return unittest.TestSuite(loader.loadTestsFromTestCase(cls) for cls in (
        Block2Tests,ArchiveProposalTests,MetadataCommandTests,CategoryArchiveTests,
        DedupTransactionTests,HourlyCheckpointTests,TurkicAdmissionTests,
        QualityPromotionTests,PublicationTests,LiveConnectionsTests,
        PublicationTransactionTests,MediaGuardTests,RestoreAcceptanceTests))

if __name__=="__main__":
    result=unittest.TextTestRunner(verbosity=2).run(suite())
    raise SystemExit(0 if result.wasSuccessful() else 1)
