import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

from v2.stage1_metadata_refresh import (collect_feed, feed_xml, directory_index,
    directory_match, confirm, build_guide, digest, playlist_rows)

class Stage1MetadataTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026,11,28,12,tzinfo=timezone.utc)
        self.row = {"position":1,"record_sha256":"a"*64,"url":"https://tv.example/live.m3u8",
                    "tvg_id":"","logo":"","group":"🇹🇷 ULUSAL-HEPSİ (427)"}
        self.channels = [{"id":"TV.tr","name":"TV","website":"https://tv.example/"}]
        self.streams = [{"channel":"TV.tr","feed":None,"url":self.row["url"]}]
        self.logos = [{"channel":"TV.tr","in_use":True,"url":"https://tv.example/logo.png"}]
        self.xml = b'<tv><channel id="TV.tr"/><programme channel="TV.tr" start="20261128110000 +0000" stop="20261128130000 +0000"><title>News</title></programme></tv>'
        self.page = b'<title>TV</title><video src="/live.m3u8"></video><img src="/logo.png" alt="TV">'
    def test_package_b_requires_publisher_for_new_guide_id(self):
        from unittest.mock import patch
        from v2.package_b_active_metadata import prepare
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)" tvg-id="",TV\nhttps://tv.example/live.m3u8\n'
        channels=[dict(self.channels[0],country="TR")]
        index=directory_index(channels,self.streams,[])
        guide_url="https://guide.example/guide.xml"
        for page,expected in [(b"<title>TV</title>",False),(self.page,True)]:
            def read(url,*args):
                if url == "https://guide.example/failed.xml":
                    raise ValueError("ASSET_HTTP_404")
                if url==guide_url:
                    return self.xml
                self.assertEqual(url,"https://tv.example/")
                return page
            with patch("v2.package_b_active_metadata.mandatory_category_blocks",return_value=set()):
                result,_,_,_,receipt=prepare(raw,b"fixture",index,[guide_url, "https://guide.example/failed.xml"],self.now,read=read)
            self.assertEqual(b'tvg-id="TV.tr"' in result,expected)
            self.assertEqual(bool(receipt["patches"]),expected)
            self.assertFalse(receipt["published"])
            self.assertEqual(receipt["coverage"], {
                "missing_logo_before": 1, "missing_tvg_id_before": 1,
                "logo_patches": 0, "tvg_id_patches": int(expected),
                "guide_channel_ids": int(expected), "records_with_programmes": int(expected),
            })
            self.assertEqual(receipt["sources"][-1]["error"], "ASSET_HTTP_404")
            self.assertEqual(receipt["missing_id_reasons"], {
                "verified_patch" if expected else "publisher_identity_unverified": 1,
            })

    def test_logo_only_rejects_foreign_language_radio_and_encryption_before_lookup(self):
        from unittest.mock import Mock, patch
        from v2.package_b_active_metadata import prepare
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",TV\n'
               b'https://tv.example/live.m3u8\n')
        for metadata in (
            {"country": "TR", "languages": ["eng"]},
            {"country": "DE", "languages": ["tur", "deu"]},
            {"country": "TR", "type": "radio"},
            {"country": "TR", "encrypted": True},
        ):
            with self.subTest(metadata=metadata):
                index = directory_index([dict(self.channels[0], **metadata)],
                                        self.streams, self.logos)
                read = Mock(side_effect=AssertionError("unexpected lookup"))
                with patch("v2.package_b_active_metadata.mandatory_category_blocks", return_value=set()):
                    result, _, _, _, receipt = prepare(
                        raw, b"fixture", index, [], self.now, read=read, logo_only=True)
                read.assert_not_called()
                self.assertEqual(result, raw)
                self.assertEqual(receipt["scope"], 0)

    def test_logo_only_corrects_existing_wrong_logo_with_publisher_proof(self):
        from unittest.mock import patch
        from v2.package_b_active_metadata import prepare
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)" tvg-id="" '
               b'tvg-logo="https://old.example/wrong.png",TV\n'
               b'https://tv.example/live.m3u8\n')
        index = directory_index([dict(self.channels[0], country="TR")],
                                self.streams, self.logos)
        for verified in (True, False):
            def read(url, *args):
                if url == "https://tv.example/":
                    return self.page if verified else b"<title>TV</title>"
                self.assertEqual(url, "https://tv.example/logo.png")
                return b"fixture image"
            with patch("v2.package_b_active_metadata.mandatory_category_blocks", return_value=set()):
                result, _, _, _, receipt = prepare(
                    raw, b"fixture", index, [], self.now, read=read,
                    decode=lambda data: None, logo_only=True)
            self.assertEqual(bool(receipt["patches"]), verified)
            if verified:
                self.assertIn(b'tvg-logo="https://tv.example/logo.png"', result)
                self.assertIn(b'tvg-id=""', result)
            else:
                self.assertEqual(result, raw)

    def test_logo_only_skips_epg_and_preserves_id(self):
        from unittest.mock import patch
        from v2.package_b_active_metadata import prepare
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)" tvg-id="",TV\n'
               b'https://tv.example/live.m3u8\n')
        index = directory_index([dict(self.channels[0], country="TR")],
                                self.streams, self.logos)
        def read(url, *args):
            if url == "https://tv.example/":
                return self.page
            self.assertEqual(url, "https://tv.example/logo.png")
            return b"fixture image"
        with patch("v2.package_b_active_metadata.mandatory_category_blocks", return_value=set()):
            result, _, _, guide, receipt = prepare(
                raw, b"fixture", index, ["https://guide.example/guide.xml"],
                self.now, read=read, decode=lambda data: None, logo_only=True)
        self.assertIn(b'tvg-logo="https://tv.example/logo.png"', result)
        self.assertIn(b'tvg-id=""', result)
        self.assertEqual(receipt["missing_id_candidates"], [])
        self.assertEqual(receipt["sources"], [])
        self.assertEqual(guide.findall("programme"), [])

    def test_missing_guide_records_exact_pending_identity_without_urls(self):
        from unittest.mock import Mock, patch
        from v2.shared_url_safe_probe import SafeFetchError
        from v2.package_b_active_metadata import prepare
        from v2.playlist_parts_manager import checksum, split_records
        raw = (b'#EXTM3U\n#EXTINF:-1 group-title="HABER (1)",TV\n'
               b'https://tv.example/live.m3u8\n')
        index = directory_index([dict(self.channels[0], country="TR")], self.streams, self.logos)
        with patch("v2.package_b_active_metadata.mandatory_category_blocks", return_value=set()):
            result, _, _, _, receipt = prepare(raw, b"fixture", index, [], self.now,
                                               read=Mock(side_effect=SafeFetchError("DNS_UNVERIFIED")))
        self.assertEqual(result, raw)
        self.assertEqual(receipt["missing_id_reasons"], {"no_current_exact_guide": 1})
        self.assertEqual(receipt["missing_id_candidates"], [{
            "position": 1, "record_sha256": checksum(split_records(raw)[1][0]),
            "channel_id": "TV.tr", "status": "no_current_exact_guide",
            "publisher_diagnostic": "DNS_UNVERIFIED",
        }])
        self.assertEqual(receipt["patches"], [])
        self.assertFalse(receipt["published"])

    def test_variant_diagnostic_cannot_accept_a_different_feed(self):
        from v2.stage1_metadata_refresh import xmltv_channel_level_hints, xmltv_name_matches
        labels = {"TV.tr@SD": {"TV"}}
        root = feed_xml(self.xml.replace(b'TV.tr"', b'TV.tr@HD"')
                        .replace(b'<channel id="TV.tr@HD"/>',
                                 b'<channel id="TV.tr@HD"><display-name>TV HD</display-name></channel>'))
        self.assertIn("TV.tr", xmltv_channel_level_hints(root, labels, self.now))
        self.assertEqual(xmltv_name_matches(root, labels, self.now), {})

    def test_publisher_reason_does_not_expose_exception_text(self):
        from v2.stage1_metadata_refresh import metadata_failure_reason
        from v2.shared_url_safe_probe import SafeFetchError
        self.assertEqual(metadata_failure_reason(SafeFetchError("DNS_UNVERIFIED")), "DNS_UNVERIFIED")
        self.assertEqual(metadata_failure_reason(ValueError("ASSET_HTTP_403")), "ASSET_HTTP_403")
        self.assertEqual(metadata_failure_reason(ValueError("https://example.invalid/?secret=1")), "ValueError")
        match = directory_match(self.row, directory_index(self.channels, self.streams, self.logos))
        diagnostics = []
        self.assertEqual(confirm(self.row, match, {}, lambda *args: b"<title>TV</title>",
                                 diagnostics=diagnostics), {})
        self.assertEqual(diagnostics, ["PUBLISHER_STREAM_MISSING"])

    def test_publisher_batches_cover_following_pages_without_replay(self):
        from v2.stage1_metadata_refresh import publisher_batches
        groups = range(1636)
        batches = list(publisher_batches(groups, 10))
        self.assertEqual([len(batch) for batch in batches], [200] * 8 + [36])
        self.assertEqual([item for batch in batches for item in batch], list(groups))
        self.assertEqual(list(publisher_batches(groups, 1)), [list(range(200))])
        self.assertEqual(list(publisher_batches([], 10)), [])

    def test_foreign_or_archived_channel_gets_no_package_b_lookup(self):
        from unittest.mock import Mock, patch
        from v2.package_b_active_metadata import prepare
        for country, group in [("AZ", "HABER (1)"), ("KZ", "ULUSAL-HEPSİ (1)"),
                               ("TR", "YABANCI ARŞİVİ (1)")]:
            with self.subTest(country=country, group=group):
                raw = (f'#EXTM3U\n#EXTINF:-1 group-title="{group}",TV\n'
                       'https://tv.example/live.m3u8\n').encode()
                index = directory_index([dict(self.channels[0], country=country)],
                                        self.streams, self.logos)
                read = Mock(side_effect=AssertionError("unexpected metadata request"))
                with patch("v2.package_b_active_metadata.mandatory_category_blocks", return_value=set()):
                    result, _, _, _, receipt = prepare(raw, b"fixture", index,
                                                      ["https://guide.example/guide.xml"], self.now, read)
                read.assert_not_called()
                self.assertEqual(result, raw)
                self.assertEqual(receipt["scope"], 0)
                self.assertEqual(receipt["patches"], [])

    def test_fresh_not_stale(self):
        claimed, fresh = collect_feed(feed_xml(self.xml),{"TV.tr"},self.now)
        self.assertEqual(claimed,{"TV.tr"})
        self.assertEqual(set(fresh),{"TV.tr"})
        _, stale = collect_feed(feed_xml(self.xml),{"TV.tr"},datetime(2026,11,30,tzinfo=timezone.utc))
        self.assertFalse(stale)
        duplicate=self.xml.replace(b'<channel id="TV.tr"/>',b'<channel id="TV.tr"/><channel id="TV.tr"/>')
        self.assertFalse(collect_feed(feed_xml(duplicate),{"TV.tr"},self.now)[1])
    def test_inert_xmltv_declaration_and_explicit_variant(self):
        from v2.stage1_metadata_refresh import xmltv_name_matches
        self.assertEqual(feed_xml(b'<!DOCTYPE tv SYSTEM "xmltv.dtd">'+self.xml).tag,"tv")
        with self.assertRaises(ValueError):
            feed_xml(b'<!DOCTYPE tv SYSTEM "https://example.com/xmltv.dtd">'+self.xml)
        with self.assertRaises(ValueError):
            feed_xml(b'<!DOCTYPE tv [<!ENTITY x "x">]>'+self.xml)
        raw=self.xml.replace(b'TV.tr',b'provider-7').replace(b'<channel id="provider-7"/>',b'<channel id="provider-7"><display-name>TV (HD)</display-name></channel>')
        root=feed_xml(raw)
        self.assertEqual(xmltv_name_matches(root,{"TV.tr@HD":{"TV"}},self.now)["TV.tr@HD"][0],"provider-7")
        self.assertFalse(xmltv_name_matches(root,{"TV.tr@SD":{"TV"}},self.now))
        mixed=feed_xml(raw.replace(b'</display-name>', b'</display-name><display-name>TV (SD)</display-name>'))
        self.assertFalse(xmltv_name_matches(mixed,{"TV.tr@HD":{"TV"},"TV.tr@SD":{"TV"}},self.now))
        compatible=feed_xml(raw.replace(b'TV (HD)',b'TV HD 720p'))
        self.assertIn("TV.tr@HD",xmltv_name_matches(compatible,{"TV.tr@HD":{"TV"}},self.now))
        self.assertFalse(xmltv_name_matches(feed_xml(raw.replace(b'TV (HD)',b'TV')),{"TV.tr@HD":{"TV"}},self.now))
    
    def test_turkish_guide_normalization_and_utc_offsets(self):
        from v2.stage1_metadata_refresh import guide_key,xmltv_name_matches
        self.assertEqual(guide_key("İŞİK ÇAĞRI ÖZÜ (720P).tr"),"isikcagriozu")
        self.assertEqual(guide_key("Işık Çağrı Özü FHD"),"isikcagriozu")
        self.assertEqual(guide_key("Az TV.az"),"aztv")
        raw='<tv><channel id="ISIK.tr"><display-name>IŞIK (HD)</display-name></channel><programme channel="ISIK.tr" start="20261128140000 +0300" stop="20261128160000 +0300"><title>Haber</title></programme></tv>'
        root=feed_xml(raw.encode())
        self.assertEqual(xmltv_name_matches(root,{"Isik.tr@HD":{"Işık"}},self.now)["Isik.tr@HD"][0],"ISIK.tr")
        self.assertFalse(xmltv_name_matches(root,{"Isik.tr@SD":{"Işık"}},self.now))
        self.assertFalse(xmltv_name_matches(root,{"Isik.tr@HD":{"Işık"}},datetime(2026,11,28,13,tzinfo=timezone.utc)))
        with self.assertRaises(ValueError):
            xmltv_name_matches(root,{"Isik.tr@HD":{"Işık"}},datetime(2026,11,28,12))

    def test_current_guide_only_does_not_verify_publisher_or_patch_playlist(self):
        from v2.stage1_metadata_refresh import guide_only_acceptance,FEEDS
        match=directory_match(self.row,directory_index(self.channels,self.streams,self.logos))
        _,fresh=collect_feed(feed_xml(self.xml),{"TV.tr"},self.now)
        source=FEEDS[0]
        active={"TV.tr":(source,fresh["TV.tr"])}
        evidence={"TV.tr":{"source_url":source,"xmltv_channel_id":"TV.tr","feed_sha256":"a"*64,"programmes":1}}
        accepted=guide_only_acceptance(self.row,match,active,evidence,self.now)
        self.assertEqual(accepted["status"],"ACCEPTED_GUIDE_ONLY")
        self.assertFalse(accepted["publisher_identity_verified"])
        self.assertFalse(accepted["automatic_apply"])
        guide,existing,new,count=build_guide(active,[],[],[accepted])
        self.assertEqual((existing,new,count),(0,0,1))
        self.assertEqual(guide.find("programme").get("channel"),"TV.tr")
        self.assertFalse(confirm(self.row,match,active,lambda *a:b"<title>TV</title>"))
        self.assertIsNone(guide_only_acceptance(self.row,match,active,{},self.now))
        self.assertIsNone(guide_only_acceptance(self.row,match,active,evidence,datetime(2026,11,30,tzinfo=timezone.utc)))
        self.assertIsNone(guide_only_acceptance(dict(self.row,tvg_id="Wrong.tr"),match,active,evidence,self.now))
        bad={"TV.tr":dict(evidence["TV.tr"],xmltv_channel_id="other")}
        self.assertIsNone(guide_only_acceptance(self.row,match,active,bad,self.now))
        self.assertIsNone(guide_only_acceptance(self.row,match,{"TV.tr":("https://unknown.example/epg",fresh["TV.tr"])},evidence,self.now))

    def test_guide_deduplicates_equivalent_timezone_intervals(self):
        root = feed_xml(self.xml)
        original = root.find("programme")
        equivalent = ET.fromstring(ET.tostring(original))
        equivalent.set("start", "20261128140000 +0300")
        equivalent.set("stop", "20261128160000 +0300")
        guide, _, _, count = build_guide(
            {"TV.tr": ("fixture", [original, equivalent])},
            [{"tvg_id": "TV.tr"}], [])
        self.assertEqual(count, 1)
        self.assertEqual(len(guide.findall("programme")), 1)

    def test_xml_entity_rejected(self):
        with self.assertRaises(ValueError):
            feed_xml(b'<!DOCTYPE tv SYSTEM "file:///etc/passwd"><tv/>')
    def test_conflicting_stream_and_id(self):
        idx=directory_index(self.channels,self.streams+[{"channel":"Other.tr","url":self.row["url"]}],self.logos)
        self.assertIsNone(directory_match(self.row,idx))
        idx=directory_index(self.channels,self.streams,self.logos)
        self.assertIsNone(directory_match(dict(self.row,tvg_id="Wrong.tr"),idx))
        self.assertIsNone(directory_match(dict(self.row,url=self.row["url"]+"?x=1"),idx))
    def test_independent_publisher_and_exact_assets(self):
        match=directory_match(self.row,directory_index(self.channels,self.streams,self.logos))
        _, fresh=collect_feed(feed_xml(self.xml),{"TV.tr"},self.now)
        active={"TV.tr":("https://guide.example/guide.xml",fresh["TV.tr"])}
        def read(url,*args):
            return self.page if url.endswith("/") else b"image"
        p=confirm(self.row,match,active,read,lambda data:None)
        self.assertEqual(p["changes"],{"tvg_id":"TV.tr","logo":"https://tv.example/logo.png"})
        self.assertNotIn("live.m3u8",json.dumps(p))
        self.assertEqual(p["evidence"]["logo"]["content_sha256"],digest(b"image"))
        self.assertFalse(confirm(self.row,match,active,lambda *a:b'<title>TV</title>',lambda d:None))
        def bad_image(_):
            raise ValueError("broken")
        self.assertEqual(confirm(self.row,match,active,read,bad_image)["changes"],{"tvg_id":"TV.tr"})
        guide,existing,new,count=build_guide(active,[],[p])
        self.assertEqual((existing,new,count),(0,1,1))
        self.assertEqual(guide.find("programme").get("channel"),"TV.tr")
    def test_playlist_never_modified_and_duplicate_attr_rejected(self):
        data=b'#EXTM3U\n#EXTINF:-1 group-title="A" tvg-id="" tvg-logo="",TV\nhttps://tv.example/live.m3u8\n'
        rows=playlist_rows(data)
        self.assertEqual(rows[0]["tvg_id"],"")
        self.assertEqual(rows[0]["position"],1)
        self.assertEqual(rows[0]["record_sha256"],digest(data.split(b'\n',1)[1]))
        self.assertTrue(playlist_rows(data.replace(b'tvg-id=""',b'tvg-id="" tvg-id="X"'))[0]["invalid"])
    def test_receipt_reconciles(self):
        p=Path(__file__).resolve().parent/"reports"/"decision-memory-20261127-index.json"
        doc=json.loads(p.read_text())
        r=doc["receipt"]
        self.assertEqual(r["checkpoint_rows"],r["restored_rows"])
        self.assertEqual(sum(r["attached_observations_by_run"].values())+r["unmatched_observations_in_encrypted_ledger"],r["source_observations"])
        self.assertEqual(r["matched_checkpoint_urls"]+r["unmatched_unique_urls"],r["source_unique_urls"])
        self.assertEqual(r["replay_insertions"],0)
        self.assertEqual(doc["artifact_retention_days"],90)

    def test_normalized_name_is_hint_only(self):
        from v2.stage1_metadata_refresh import candidate_by_name,name_index
        channels=[dict(self.channels[0],country="TR",languages=["tur"],alt_names=["TV Haber"])]
        idx=directory_index(channels,[],self.logos)
        row=dict(self.row,name=" TV   HABER ",country="tr",language="tur")
        match=candidate_by_name(row,idx,name_index(idx))
        self.assertIsNotNone(match)
        self.assertFalse(confirm(row,match,{},lambda *a:b"<title>TV Haber</title>",lambda d:None))
        self.assertIsNone(candidate_by_name(dict(row,country="AZ"),idx,name_index(idx)))
        self.assertIsNone(candidate_by_name(dict(row,language="eng"),idx,name_index(idx)))
        ambiguous=directory_index(channels+[dict(channels[0],id="Other.tr")],[],self.logos)
        self.assertIsNone(candidate_by_name(row,ambiguous,name_index(ambiguous)))

    def test_metadata_patch_is_sha_bound_and_nonwriting(self):
        from v2.stage1_metadata_refresh import metadata_patch
        raw=b'#EXTM3U\n#EXTINF:-1 group-title="A" tvg-id="" tvg-logo="",TV\nhttps://tv.example/live.m3u8\n'
        row=playlist_rows(raw)[0]
        match=directory_match(row,directory_index(self.channels,self.streams,self.logos))
        _,fresh=collect_feed(feed_xml(self.xml),{"TV.tr"},self.now)
        p=confirm(row,match,{"TV.tr":("https://guide.example/guide.xml",fresh["TV.tr"])},
                  lambda url,*a:self.page if url.endswith("/") else b"image",lambda d:None)
        patch=metadata_patch(raw,[p])
        self.assertFalse(patch["applied"])
        self.assertEqual(patch["playlist_sha256"],digest(raw))
        self.assertEqual(patch["operations"][0]["fields"]["tvg-id"]["new"],"TV.tr")
        self.assertNotIn("live.m3u8",json.dumps(patch))
        with self.assertRaises(ValueError):
            metadata_patch(raw,[p,p])
        with self.assertRaises(ValueError):
            metadata_patch(raw.replace(b",TV",b",Other"),[p])

    def test_replacement_sources_are_unique_https_and_old_endpoints_removed(self):
        from v2.stage1_metadata_refresh import FEEDS,BACKUP_FEEDS,public_asset
        urls=FEEDS+BACKUP_FEEDS
        self.assertEqual(len(urls),len(set(urls)))
        self.assertTrue(all(public_asset(url) for url in urls))
        self.assertFalse(any("iptv-epg.org" in url or "epg.tvcdn.net" in url for url in urls))
        self.assertTrue(any("epghost" in url for url in urls))

    def test_epg_scope_requires_reviewed_av_and_target_identity(self):
        from v2.stage1_metadata_refresh import scoped_match,name_index,target_directory_channel
        channel=dict(self.channels[0],country="TR")
        idx=directory_index([channel],self.streams,self.logos)
        healthy={digest(self.row["url"].encode())}
        self.assertIsNotNone(scoped_match(self.row,idx,name_index(idx),set(),healthy))
        self.assertIsNone(scoped_match(self.row,idx,name_index(idx),set(),set()))
        foreign=directory_index([dict(channel,country="DE",languages=["deu"])],self.streams,self.logos)
        self.assertIsNone(scoped_match(self.row,foreign,name_index(foreign),set(),healthy))
        self.assertTrue(target_directory_channel({"country":"DE","languages":["tur"]}))
        foreign_turkish=directory_index([dict(channel,country="DE",languages=["tur"])],self.streams,self.logos)
        self.assertIsNone(scoped_match(self.row,foreign_turkish,name_index(foreign_turkish),set(),healthy))
        self.assertFalse(target_directory_channel({"country":"CY","languages":["ell"]}))
        self.assertTrue(target_directory_channel({"country":"CY","languages":["tur"]}))
        self.assertTrue(target_directory_channel({"country":"AZ"}))
        az = directory_index([dict(channel, country="AZ")], self.streams, self.logos)
        self.assertIsNone(scoped_match(self.row, az, name_index(az), set(), healthy))

    def test_xmltv_name_join_current_unique_and_publisher_guard(self):
        from v2.stage1_metadata_refresh import xmltv_name_matches
        raw=self.xml.replace(b'<channel id="TV.tr"/>',b'<channel id="provider-7"><display-name>  Tv  </display-name></channel>').replace(b'programme channel="TV.tr"',b'programme channel="provider-7"')
        root=feed_xml(raw)
        labels={"TV.tr":{"TV"}}
        result=xmltv_name_matches(root,labels,self.now)
        self.assertEqual(result["TV.tr"][0],"provider-7")
        self.assertEqual(len(result["TV.tr"][1]),1)
        self.assertFalse(xmltv_name_matches(root,labels,datetime(2026,11,30,tzinfo=timezone.utc)))
        self.assertFalse(xmltv_name_matches(root,{"TV.tr":{"TV"},"Other.tr":{"TV"}},self.now))
        self.assertFalse(xmltv_name_matches(root,{"TV.tr@HD":{"TV"}},self.now))
        duplicate=raw.replace(b'</channel>',b'</channel><channel id="provider-8"><display-name>TV</display-name></channel>',1)
        self.assertFalse(xmltv_name_matches(feed_xml(duplicate),labels,self.now))
        duplicate_id=raw.replace(b'</channel>',b'</channel><channel id="provider-7"/>',1)
        self.assertFalse(xmltv_name_matches(feed_xml(duplicate_id),labels,self.now))
        active={"TV.tr":("https://guide.example/guide.xml",result["TV.tr"][1])}
        match=directory_match(self.row,directory_index(self.channels,self.streams,self.logos))
        self.assertFalse(confirm(self.row,match,active,lambda *a:b"<title>TV</title>"))
        proposal=confirm(self.row,match,active,lambda *a:self.page)
        self.assertEqual(proposal["changes"]["tvg_id"],"TV.tr")
        guide,_,_,count=build_guide(active,[],[proposal])
        self.assertEqual(count,1)
        self.assertEqual(guide.find("programme").get("channel"),"TV.tr")

    def test_metadata_scope_blocks_archive_before_any_lookup(self):
        from unittest.mock import patch
        from v2.stage1_metadata_refresh import active_metadata_group, scoped_match
        for group in ("DELETED_BROKEN_ARCHIVE","DEDUP_ARCHIVE","GİZLİ HABER",
                      "YABANCI ARŞİVİ (15940)","TÜRK ARŞİVİ (1)","ANA ARŞİV",
                      "🗂️ YEDEKLER (1519)","",None,"Unknown"):
            self.assertFalse(active_metadata_group(group),group)
            with patch("v2.stage1_metadata_refresh.directory_match",side_effect=AssertionError("Lookup forbidden")), patch("v2.stage1_metadata_refresh.candidate_by_name",side_effect=AssertionError("Lookup forbidden")):
                self.assertIsNone(scoped_match(dict(self.row,group=group),None,None,None,{digest(self.row["url"].encode())}))
        for group in ("⭐ FAVORİLER 2 (1)","🇹🇷 ULUSAL-HEPSİ (427)","📺 HABER (84)","🕌 DİNİ (22)","🎧 MÜZİK (46)"):
            self.assertTrue(active_metadata_group(group),group)

    def test_clear_target_metadata_scope_exclusions(self):
        from unittest.mock import patch
        from v2.stage1_metadata_refresh import metadata_scope
        from v2.test_block3_turkic_admission import candidate
        good=candidate()
        foreign=dict(candidate("https://example.invalid/foreign"),origin="DE",language="tur",speech_review_verified=True)
        encrypted=dict(candidate("https://example.invalid/drm"),encryption_status="ENCRYPTED")
        blocked=candidate("https://example.invalid/blocked")
        unknown=dict(candidate("https://example.invalid/unknown"),encryption_evidence_verified=False)
        self.assertEqual(metadata_scope(None,[good]),set())
        with patch("package_a_transaction.mandatory_category_blocks",return_value={blocked["url_sha256"]}):
            self.assertEqual(metadata_scope(b"fixture",[good,foreign,encrypted,blocked,unknown]),{good["url_sha256"]})

class PublisherAliasTypingTests(unittest.TestCase):
    def test_exact_url_retains_valid_names_despite_malformed_aliases(self):
        from v2.stage1_metadata_refresh import directory_index, directory_match
        url = "https://example.invalid/live.m3u8"
        site = "https://example.invalid/publisher"
        for aliases, expected in ((7, {"Fixture TV"}), ("Other TV", {"Fixture TV", "Other TV"})):
            with self.subTest(aliases=aliases):
                index = directory_index(
                    [dict(id="Fixture.tr", name="Fixture TV", alt_names=aliases, website=site)],
                    [dict(channel="Fixture.tr", url=url)], [],
                )
                match = directory_match({"url": url, "tvg_id": ""}, index)
                self.assertEqual(match[:3], ("Fixture.tr", site, expected))


if __name__ == "__main__":
    unittest.main()
