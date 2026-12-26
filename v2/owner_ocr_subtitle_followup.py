"""Bounded follow-up of only missing branding OCR and actual subtitle evidence.
Use two existing official news targets, exact hashes and real exclusions. No new
channel, media publication, automatic health decision or repeated quality audit.
"""
import hashlib,json,math,os,re,subprocess
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from pathlib import Path
from v2.owner_media_engine_acceptance import publisher_chain, label_key, sha, finite_number

BASE='36e6e23557e6c9421497a7a1542b959639ac4f8e'
PLAYLIST_SHA='48a7c7bc68963d2223032ec895a9cc75690e5bc3d8d899c7b2bd781883b58bae'
SIGNED_PIN='e845244254fbc5b3f248d0698fe07f68e73d7abc6d9d55bcc444e30b036f4a52'
SIGNED='v2/reports/stream-health-history/2026-12-26-scheduled-signed.json'
TARGETS=(
 (217,'b088cb0a979cfc95dcb398d5490b12d30ee869bdb49e26b912ccb61b6b3a01a8','7a9a514c7b93bf56a0223dfdcf289822429772e1b47eb12a06e40508a134bfa7',('İLKE TV','ILKE TV','ILKETV')),
 (343,'69fbb56caf0dd2dcf547c326e4af69644142e4972f20169ae871cfaa26b28742','4c5ca8294e02df6c52a7c406378996158a28df835cd85d3385b0a77a09221beb',('TRT HABER','TRTHABER')),
)
TRT_PAGE='https://www.trthaber.com/canli-yayin-izle/trt-haber/'
TRT_PARENT='https://tv-trthaber.medya.trt.com.tr/master.m3u8'

class OfficialTRTPage(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.title=[];self.in_title=False;self.sources=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='title':self.in_title=True
  if tag in ('source','video') and a.get('src'):self.sources.add(urljoin(TRT_PAGE,a['src']))
 def handle_endtag(self,tag):
  if tag=='title':self.in_title=False
 def handle_data(self,data):
  if self.in_title:self.title.append(data)

def trt_publisher(address,read,blocked):
 from v2.shared_url_identity import url_hashes
 from v2.clear_stream_policy import manifest_status
 if sha(address.encode())!=TARGETS[1][2]:raise ValueError('Wrong pinned TRT address')
 if url_hashes(address)&blocked: return {'status':'AUTHENTICATED_EXCLUSION_BLOCKED'}
 b=read(TRT_PAGE,2_000_000,8);t=b.decode('utf-8','strict');p=OfficialTRTPage();p.feed(t)
 if 'trt haber' not in label_key(' '.join(p.title)):
  return {'status':'PUBLISHER_LABEL_NOT_VERIFIED','publisher_page_sha256':sha(b)}
 # Only a precise linked player URL, never a same-domain assertion.
 literal=set(re.findall(r'''["'](https://tv-trthaber\.medya\.trt\.com\.tr/master(?:_1440p)?\.m3u8)["']''',t))|p.sources
 if address in literal:return {'status':'EXACT_OFFICIAL_PLAYER_SOURCE','publisher_url_confirmed':True,'publisher_page_sha256':sha(b)}
 if TRT_PARENT not in literal or url_hashes(TRT_PARENT)&blocked:
  return {'status':'EXACT_PLAYER_SOURCE_NOT_VERIFIED','publisher_page_sha256':sha(b)}
 manifest=read(TRT_PARENT,256000,8)
 if manifest_status(manifest)=='ENCRYPTED':return {'status':'ENCRYPTED_MASTER'}
 lines=manifest.decode('utf-8-sig').splitlines()
 variants={urljoin(TRT_PARENT,line) for prev,line in zip(lines,lines[1:]) if prev.startswith('#EXT-X-STREAM-INF:') and line and not line.startswith('#')}
 return {'status':'EXACT_OFFICIAL_VARIANT' if address in variants else 'EXACT_PLAYER_SOURCE_NOT_VERIFIED','publisher_url_confirmed':address in variants,'publisher_page_sha256':sha(b),'master_sha256':sha(manifest)}

def current_targets(raw,signed,targets=TARGETS):
 from v2.step7_existing_health import scope_selection
 from v2.stream_health_monitor import category_key,QUARANTINE
 from v2.setup_scope_guard import _unique
 if sha(raw)!=PLAYLIST_SHA or sha(signed)!=SIGNED_PIN:raise ValueError('Pinned playlist or health day changed')
 d=json.loads(signed,object_pairs_hook=_unique)['payload'];report=d['report']
 if d['source']['run_id']!=51943272786 or report['playlist_sha256']!=PLAYLIST_SHA:raise ValueError('Wrong actual health source')
 if report['date']!='2026-12-26':raise ValueError('Wrong scheduled day')
 _,rows,_=scope_selection(raw,expected_sha=PLAYLIST_SHA,active_count=374,quarantine_count=141)
 out={}
 for pos,record,url,labels in targets:
  matches=[r for r in rows if r['position']==pos and r['record_sha256']==record and r['url_sha256']==url]
  if len(matches)!=1 or category_key(matches[0]['category'])==QUARANTINE or sha(matches[0]['_url'].encode())!=url:raise ValueError('Changed target')
  if report['observations'][url]['day_result']['status']!='OK':raise ValueError('No matching decoded scheduled evidence')
  out[url]=(matches[0]['_url'],labels)
 return out

def exact_brand(text,labels):
 from v2.stage2_unified_runner import broadcast_label_match
 lines=[x.strip() for x in text.splitlines() if x.strip()]
 # Station logos can be stacked, but never accept vague substrings or a single generic word.
 candidates=lines+[' '.join(pair) for pair in zip(lines,lines[1:])]
 variants=tuple(labels)+tuple(x.replace(' ','') for x in labels)
 return broadcast_label_match('\n'.join(candidates),variants)

def ocr_frames(data,fmt,exe,labels,runner=subprocess.run):
 """Three video-only frames, four logo-corner crops each; no audio or images retained."""
 import io
 from PIL import Image
 matches=set();frames=set();attempts=0
 for at in (1,6,12):
  p=runner([str(exe),'-nostdin','-hide_banner','-loglevel','error','-threads','1','-protocol_whitelist','pipe','-f',fmt,'-i','pipe:0','-ss',str(at),'-map','0:v:0','-an','-frames:v','1','-vf','scale=1280:-2','-f','image2pipe','-vcodec','png','pipe:1'],input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30,check=False)
  if p.returncode or not 0<len(p.stdout)<4_000_000:continue
  frame_hash=sha(p.stdout);frames.add(frame_hash)
  with Image.open(io.BytesIO(p.stdout)) as img:
   w,h=img.size;cw,ch=max(1,int(w*.4)),max(1,int(h*.3))
   for crop in ((0,0,cw,ch),(w-cw,0,w,ch),(0,h-ch,cw,h),(w-cw,h-ch,w,h)):
    out=io.BytesIO();img.crop(crop).convert('L').save(out,format='PNG');attempts+=1
    q=runner(['tesseract','stdin','stdout','-l','tur+eng','--psm','6'],input=out.getvalue(),stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=20,check=False)
    if q.returncode==0 and exact_brand(q.stdout[:4096].decode('utf-8','replace'),labels):matches.add(frame_hash)
 return {'frames_observed':len(frames),'ocr_attempts':attempts,'matching_frame_hashes':sorted(matches),'branding_seen':bool(matches)}

def evaluate(captures,publisher,subtitle):
 branded=[c for c in captures if c.get('single_av_program') is True and c.get('branding_seen') is True and c.get('matching_frame_hashes') and re.fullmatch(r'[0-9a-f]{64}',c.get('sample_sha256',''))]
 two=len({c['sample_sha256'] for c in branded})>=2 and len({f for c in branded for f in c['matching_frame_hashes']})>=2
 # An OCR-only follow-up deliberately makes no fresh, same-capture ASR claim.
 return {'ocr_live_branding_verified':bool(two),'publisher_page_url_verified':publisher.get('publisher_url_confirmed') is True,
         'independent_subtitle_language_verified':subtitle.get('independent_review',{}).get('subtitle_language_verified') is True,
         'same_capture_full_identity_verified':False,'publication_authorized':False}

def main():
 from v2.playlist_parts_manager import ROOT,PLAYLIST
 from v2.package6_setup_security import playlist_integrity
 from v2.step7_existing_health import existing_media_exclusions
 from v2.shared_url_identity import url_hashes
 from v2.stage1_metadata_refresh import fetch,metadata_failure_reason
 from v2.setup_scope_guard import _unique
 from shared_url_safe_probe import owner_iptv_scope,program_table
 from v2.yedekler_quality_review import get_quality_decoder,inspect
 from v2.stage2_subtitle_rendition import observe_rendition
 from v2.turkish_webvtt_evidence import configured_subtitle_classifier
 from v2.stream_health_job import write_output
 env=os.environ
 if any(env.get(k)!=v for k,v in {'GITHUB_REPOSITORY':'Madsc55/MADSC55-TV-V2','GITHUB_ACTOR':'Madsc55','GITHUB_TRIGGERING_ACTOR':'Madsc55','GITHUB_REF':'refs/heads/main','GITHUB_EVENT_NAME':'push','GITHUB_RUN_ATTEMPT':'1','V2_OCR_SUBTITLE_BASE':BASE}.items()):raise ValueError('Exact OWNER one-shot required')
 event=json.loads(Path(env['GITHUB_EVENT_PATH']).read_bytes(),object_pairs_hook=_unique);head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
 if event.get('before')!=BASE or event.get('after')!=head or head!=env['GITHUB_SHA'] or subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=ROOT,text=True).strip():raise ValueError('Unverified MAIN')
 state=json.loads((ROOT/'v2/tasks/state.json').read_bytes(),object_pairs_hook=_unique);plan=state['owner_nine_step_plan_20261223']
 if plan.get('technical_setup_complete') is not True or state['owner_scope_20261222'].get('channel_discovery_on_hold') is not True or any(plan.get(k) is not False for k in ('channel_search_enabled','automatic_merge_enabled','physical_channel_writes_enabled')):raise ValueError('Read-only limits changed')
 integrity=playlist_integrity(ROOT);targets=current_targets(PLAYLIST.read_bytes(),(ROOT/SIGNED).read_bytes());temp=Path(env['RUNNER_TEMP']).resolve()
 if temp==ROOT or ROOT in temp.parents or not temp.is_dir():raise ValueError('Isolated runner required')
 blocked=existing_media_exclusions(ROOT,temp,env);os.environ.pop('V2_ARCHIVE_PASSPHRASE',None);exe=get_quality_decoder()
 if not exe:raise ValueError('Local decoder unavailable')
 results=[]
 for identity,(address,labels) in targets.items():
  publisher={'status':'AUTHENTICATED_EXCLUSION_BLOCKED'};sub={'status':'NOT_ATTEMPTED'};captures=[]
  if not url_hashes(address)&blocked:
   try:publisher=publisher_chain(address,fetch) if identity==TARGETS[0][2] else trt_publisher(address,fetch,blocked)
   except Exception as e:publisher={'status':metadata_failure_reason(e)}
   if publisher.get('publisher_url_confirmed') is True:
    def capture(data,fmt):
     programs=program_table(data) if fmt=='mpegts' else []
     if len(programs)!=1 or not programs[0]['video_pids'] or not programs[0]['audio_pids']:return {'single_av_program':False,'program_count':len(programs)}
     return {'single_av_program':True,'sample_sha256':sha(data),**ocr_frames(data,fmt,exe,labels)}
    with owner_iptv_scope(address,blocked,{address},active_audit=True):
     for _ in range(2):
      rows=inspect(address,exe,timeout=12,seconds=20,language_probe=capture)
      if len(rows)==1 and rows[0].get('video') is True and rows[0].get('full_sample') is True and not rows[0].get('quality_flags'):
       captures.append(rows[0].get('language_review',{}))
     def subtitle_read(url,limit,timeout):
      if urlsplit(url).scheme!='https' or urlsplit(url).netloc!=urlsplit(address).netloc or url_hashes(url)&blocked:raise ValueError('Unreviewed subtitle origin')
      return fetch(url,limit,timeout)
     try:sub=observe_rendition(address,read=subtitle_read,classify=configured_subtitle_classifier(env))
     except Exception as e:sub={'status':metadata_failure_reason(e)}
  results.append({'url_sha256':identity,'publisher':publisher,'captures':captures,'subtitle':sub,'acceptance':evaluate(captures,publisher,sub)})
 if playlist_integrity(ROOT)!=integrity:raise ValueError('Playlist changed')
 report={'source':{'repository':env['GITHUB_REPOSITORY'],'head_sha':head,'run_id':int(env['GITHUB_RUN_ID']),'event':'push','run_attempt':1},'playlist_sha256':PLAYLIST_SHA,'results':results,'new_discovery':False,'physical_changes':False,'repeated_quality_acceptance_claimed':False}
 write_output(temp/'owner-ocr-subtitle-followup.json',report,ROOT,temp);print('OWNER_OCR_SUBTITLE_OBSERVED',len(results),flush=True)
if __name__=='__main__':main()
