"""One exact, read-only existing official news broadcast measurement.
No discovery, protected-source admission, channel writes, or health streaks.
Only redacted evidence leaves the isolated runner; no audio/video is retained.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from pathlib import Path

BASE = '3d9b3801b6daac78e49e75e93eb49e111a41055d'
PLAYLIST_SHA = '48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae'
POSITION = 217
RECORD_SHA = 'b088cb0a979cfc95dcb398d5490b12d30ee869bdb49e26b912ccb61b6b3a01a8'
URL_SHA = '7a9a514c7b93bf56a0223dfdcf289822429772e1b47eb12a06e40508a134bfa7'
PAGE = 'https://ilketv.com.tr/canli-yayin/'
FRAME = 'https://stream.ilketv.com.tr/frame-md.html'
LABELS = ('İLKE TV', 'ILKE TV')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def label_key(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c))

class OfficialPage(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.frames, self.streams, self.title = set(), set(), []
        self.in_title = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title': self.in_title = True
        if tag == 'iframe' and a.get('src'): self.frames.add(urljoin(self.base,a['src']))
        if tag in ('source','video') and a.get('src'): self.streams.add(urljoin(self.base,a['src']))
    def handle_endtag(self, tag):
        if tag == 'title': self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title.append(data)

def publisher_chain(address, read):
    """Current official page must link its precise player and exact existing HLS."""
    if sha(address.encode()) != URL_SHA:
        raise ValueError('Wrong pinned URL')
    page_bytes = read(PAGE,2_000_000,8)
    outer = OfficialPage(PAGE); outer.feed(page_bytes.decode('utf-8','strict'))
    page_pin = sha(page_bytes)
    if 'ilke tv' not in label_key(' '.join(outer.title)) or FRAME not in outer.frames:
        return {'status':'OFFICIAL_PLAYER_LINK_NOT_VERIFIED','publisher_page_sha256':page_pin}
    frame_bytes = read(FRAME,2_000_000,8)
    frame_text = frame_bytes.decode('utf-8','strict')
    frame = OfficialPage(FRAME); frame.feed(frame_text)
    # Match exact literal linked source in the approved player, not substring/domain hints.
    literals = re.findall(r'''["']((?:https://stream\.ilketv\.com\.tr)?/?hls/[A-Za-z0-9._/-]+\.m3u8)["']''', frame_text)
    matches = address in frame.streams or address in {urljoin(FRAME,x) for x in literals}
    return {'status':'EXACT_OFFICIAL_PLAYER_SOURCE' if matches else 'EXACT_PLAYER_SOURCE_NOT_VERIFIED',
            'publisher_page_sha256':page_pin,'player_page_sha256':sha(frame_bytes),
            'publisher_url_confirmed':matches}

def authorized_target(raw):
    from v2.step7_existing_health import scope_selection
    from v2.stream_health_monitor import category_key,QUARANTINE
    if sha(raw)!=PLAYLIST_SHA: raise ValueError('Canonical scope changed')
    _, rows, _ = scope_selection(raw,expected_sha=PLAYLIST_SHA,active_count=374,quarantine_count=141)
    matches=[r for r in rows if r['position']==POSITION and r['record_sha256']==RECORD_SHA and r['url_sha256']==URL_SHA]
    if len(matches)!=1 or category_key(matches[0]['category'])==QUARANTINE:
        raise ValueError('Pinned current non-quarantine record missing')
    r=matches[0]
    if sha(r['_url'].encode())!=URL_SHA: raise ValueError('URL evidence mismatch')
    return r['_url']

def finite_number(v, minimum=0, maximum=None):
    return type(v) in (int,float) and math.isfinite(v) and v>=minimum and (maximum is None or v<=maximum)

def summarize(attempts, publisher, subtitle):
    """Never infer quality or identity from duplicate, partial, or ambiguous captures."""
    good=[]
    for a in attempts:
        if not isinstance(a,list) or len(a)!=1: continue
        r=a[0]; local=r.get('language_review',{}); measurements=local.get('measurements',{})
        timing=r.get('av_timestamp_evidence',{})
        if not (r.get('video') is True and r.get('audio') is True and r.get('full_sample') is True and
                r.get('contiguous_timestamps') is True and not r.get('quality_flags') and
                timing.get('status')=='AV_TIMESTAMP_ALIGNED' and local.get('capture_status')=='CAPTURED' and
                local.get('single_av_program') is True and
                re.fullmatch(r'[0-9a-f]{64}',local.get('sample_sha256','')) and
                re.fullmatch(r'[0-9a-f]{64}',local.get('program_sha256',''))): continue
        good.append((r,local,measurements))
    distinct=len(good)==2 and len({l['sample_sha256'] for _,l,_ in good})==2 and len({l['program_sha256'] for _,l,_ in good})==1
    def tr_speech(local):
        a=local.get('asr',{})
        return a.get('speech_detected') is True and a.get('detected_language') in {'tr','tur'} and finite_number(a.get('language_probability'),.8,1)
    asr=distinct and all(tr_speech(l) for _,l,_ in good)
    ocr=distinct and all(l.get('ocr',{}).get('catalogue_label_observed') is True for _,l,_ in good)
    quality=distinct and all(finite_number(r.get('observed_video_fps'),1,240) and r.get('observed_fps_method')=='decoded_frame_pts_span' and
        finite_number(r.get('startup_seconds'),0,180) and all(finite_number(m.get(k),1) for k in ('width','height','video_bitrate')) for r,_,m in good)
    return {'av_timestamp_alignment_verified':bool(distinct),'perceptual_lip_sync_verified':False,
            'asr_live_turkish_samples_verified':bool(asr),'ocr_live_branding_verified':bool(ocr),
            'publisher_page_and_broadcast_identity_verified':bool(publisher.get('publisher_url_confirmed') is True and asr and ocr),
            'quality_metrics_verified':bool(quality),'independent_subtitle_language_verified':subtitle.get('independent_review',{}).get('subtitle_language_verified') is True,
            'dash_live_accepted':False,'mpts_live_pid_accepted':False,'publication_authorized':False}

def redacted_attempt(rows):
    record=[]
    for r in rows:
        l=r.get('language_review',{}); a=l.get('asr',{}); o=l.get('ocr',{}); m=l.get('measurements',{})
        record.append({**{k:r[k] for k in ('status','video','audio','video_seconds','audio_seconds','av_timestamp_evidence','observed_video_fps','observed_fps_method','contiguous_timestamps','quality_flags','full_sample','startup_seconds') if k in r},
                       'local':{'status':l.get('capture_status'),'sample_sha256':l.get('sample_sha256'),'single_av_program':l.get('single_av_program'),'program_sha256':l.get('program_sha256'),'program_count':l.get('program_count'),
                                'speech_detected':a.get('speech_detected'),'language':a.get('detected_language'),'confidence':a.get('language_probability'),'branding_seen':o.get('catalogue_label_observed'),
                                'measurements':{k:m[k] for k in ('width','height','video_bitrate','bitrate_method','subtitle_tracks') if k in m}}})
    return record

def main():
    from v2.playlist_parts_manager import ROOT,PLAYLIST
    from v2.package6_setup_security import playlist_integrity
    from v2.step7_existing_health import existing_media_exclusions
    from v2.setup_scope_guard import _unique
    from v2.shared_url_identity import url_hashes
    from v2.stage1_metadata_refresh import fetch,metadata_failure_reason
    from shared_url_safe_probe import owner_iptv_scope,program_table
    from v2.yedekler_quality_review import get_quality_decoder,inspect
    from v2.stage2_unified_runner import observe_local
    from v2.stage2_subtitle_rendition import observe_rendition
    from v2.turkish_webvtt_evidence import configured_subtitle_classifier
    from v2.stream_health_job import write_output
    from faster_whisper import WhisperModel
    env=os.environ
    if any(env.get(k)!=v for k,v in {'GITHUB_REPOSITORY':'Madsc55/MADSC55-TV-V2','GITHUB_ACTOR':'Madsc55','GITHUB_TRIGGERING_ACTOR':'Madsc55','GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'push','GITHUB_RUN_ATTEMPT':'1','V2_MEDIA_ACCEPTANCE_BASE':BASE}.items()):
        raise ValueError('Exact OWNER one-shot required')
    event=json.loads(Path(env['GITHUB_EVENT_PATH']).read_bytes(),object_pairs_hook=_unique)
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    if event.get('before')!=BASE or event.get('after')!=head or head!=env['GITHUB_SHA']:
        raise ValueError('Wrong MAIN source event')
    if subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=ROOT,text=True).strip():
        raise ValueError('Unverified checkout')
    state=json.loads((ROOT/'v2/tasks/state.json').read_bytes(),object_pairs_hook=_unique)
    plan=state['owner_nine_step_plan_20261223']
    release=state['owner_scope_20261222']
    if (plan.get('technical_setup_complete') is not True or release.get('channel_discovery_on_hold') is not True
            or any(plan.get(k) is not False for k in ('channel_search_enabled','automatic_merge_enabled','physical_channel_writes_enabled'))):
        raise ValueError('Existing-channel read-only limits changed')
    integrity=playlist_integrity(ROOT)
    address=authorized_target(PLAYLIST.read_bytes())
    temp=Path(env['RUNNER_TEMP']).resolve()
    if temp==ROOT or ROOT in temp.parents or not temp.is_dir(): raise ValueError('Isolated runner required')
    blocked=existing_media_exclusions(ROOT,temp,env)
    os.environ.pop('V2_ARCHIVE_PASSPHRASE',None)
    publisher={'status':'AUTHENTICATED_EXCLUSION_BLOCKED'}; attempts=[]; subtitle={'status':'NOT_ATTEMPTED'}
    if not url_hashes(address)&blocked:
        try: publisher=publisher_chain(address,fetch)
        except Exception as e: publisher={'status':metadata_failure_reason(e)}
        if publisher.get('publisher_url_confirmed') is True:
            exe=get_quality_decoder()
            if not exe: raise ValueError('Local decoder unavailable')
            model=WhisperModel(env['V2_AUDIT_WHISPER_MODEL'],device='cpu',compute_type='int8',cpu_threads=2,num_workers=1,local_files_only=True)
            def capture(data,fmt):
                programs=program_table(data) if fmt=='mpegts' else []
                if len(programs)!=1 or not programs[0]['video_pids'] or not programs[0]['audio_pids']:
                    return {'capture_status':'UNVERIFIED_PROGRAM','program_count':len(programs)}
                local=observe_local(data,fmt,exe,model,identity_labels=LABELS)
                local.update(single_av_program=True,program_count=1,program_sha256=sha(json.dumps(programs[0],sort_keys=True).encode()))
                return local
            # Exact existing official news address only; no protected-root override.
            with owner_iptv_scope(address,blocked,{address},active_audit=True):
                for _ in range(2): attempts.append(inspect(address,exe,seconds=20,timeout=180,language_probe=capture))
                def subtitle_read(url,limit,timeout):
                    if (urlsplit(url).scheme!='https' or urlsplit(url).netloc!=urlsplit(address).netloc
                            or url_hashes(url)&blocked):
                        raise ValueError('Unreviewed subtitle origin')
                    return fetch(url,limit,timeout)
                try:
                    subtitle=observe_rendition(address,read=subtitle_read,classify=configured_subtitle_classifier(env))
                except Exception as e: subtitle={'status':metadata_failure_reason(e)}
    if playlist_integrity(ROOT)!=integrity: raise ValueError('Canonical files changed')
    result={'source':{'repository':env['GITHUB_REPOSITORY'],'head_sha':head,'run_id':int(env['GITHUB_RUN_ID']),'event':'push','run_attempt':1},'playlist_sha256':PLAYLIST_SHA,'target_url_sha256':URL_SHA,'target_record_sha256':RECORD_SHA,
            'publisher':publisher,'attempts':[redacted_attempt(a) for a in attempts],'subtitle':subtitle,
            'acceptance':summarize(attempts,publisher,subtitle),'dash_scope':{'eligible_official_addresses':0,'unverified_third_party_addresses':6,'historical_http404_addresses':5},
            'mpts_scope':{'explicit_program_records':0},'new_discovery':False,'physical_changes':False,'live_generic_production_accepted':False}
    write_output(temp/'owner-media-acceptance.json',result,ROOT,temp)
    print('OWNER_MEDIA_ACCEPTANCE_OBSERVED',publisher.get('status'),len(attempts),flush=True)

if __name__=='__main__': main()
