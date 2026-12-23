"""Strict new-name and trusted publisher logo preparation; no live writes."""
import unicodedata
from v2.owner_name_review import turkish_upper
from v2.owner_metadata_filter import target_channel, excluded_metadata
from v2.package2_evidence import assets, digest_url
from v2.approved_logo_fill import blank_logo_record, approved_entries
from v2.playlist_parts_manager import checksum, split_records
from v2.channel_command_engine import record_url


def clean_new_name(name):
    if not isinstance(name, str) or any(unicodedata.category(c) in {"Cc", "Cf", "Cs"} or c in ',"' for c in name):
        raise ValueError("Unsafe channel display name")
    result = turkish_upper(" ".join(name.split()))
    if not result or len(result) > 160:
        raise ValueError("Invalid channel display name")
    return result


def reviewed_logo(candidate, evidence):
    """Match independent publisher evidence to the exact channel and stream."""
    if not target_channel(candidate) or excluded_metadata(candidate):
        raise ValueError("Channel outside logo scope")
    channel = candidate.get("channel_id")
    if not isinstance(channel, str) or not channel or evidence.get("url_sha256") != digest_url(candidate["url"]):
        raise ValueError("Unbound logo evidence")
    logo = assets(channel, evidence)["logo"]
    if not logo:
        raise ValueError("Verified publisher logo required")
    return logo


def prepare_blank_logos(raw, registry_bytes, expected_sha):
    """Use only the reviewed registry. Keep every other byte unchanged."""
    if checksum(raw) != expected_sha:
        raise ValueError("Stale playlist")
    registry = approved_entries(registry_bytes)
    header, records = split_records(raw)
    from collections import Counter
    counts = Counter(checksum(r) for r in records)
    changed = []
    output = []
    for row in records:
        identity = checksum(row)
        entry = registry.get(identity)
        if entry is None:
            output.append(row)
            continue
        if counts[identity] != 1 or len(changed) >= 250:
            raise ValueError("Ambiguous or oversized logo batch")
        output.append(blank_logo_record(row, entry))
        changed.append(entry["name"])
    result = header + b"".join(output)
    if split_records(result) != (header, output):
        raise ValueError("Record reconstruction failed")
    return result, changed


def require_owner_publication_release(state):
    """Technical command previews are allowed; submission needs separate OWNER release."""
    scope=state.get("owner_scope_20261222",{}) if isinstance(state,dict) else {}
    plan=state.get("owner_nine_step_plan_20261223",{}) if isinstance(state,dict) else {}
    if (scope.get("setup_only") is not False or scope.get("channel_testing_on_hold") is not False
            or plan.get("physical_channel_writes_enabled") is not True):
        raise ValueError("OWNER setup-first hold: physical channel submission is not enabled")


def prepare_chat_command(client, command, expected_sha, locked, observations, secret, output, *, submit=False):
    """Explicit foreground OWNER command through existing physical preflight.
    Default is check-only; never merges or schedules.
    """
    from v2.owner_physical_pr import publish
    if type(submit) is not bool:
        raise ValueError("Explicit submit flag required")
    return publish(client, command, expected_sha, locked, observations, secret, output, check_only=not submit)


def discover_reviewed_logo(candidate, evidence_rows, *, read_asset):
    """Select one independently reviewed publisher image and verify exact bytes.
    No unreviewed publisher URLs are fetched. The supplied reader must enforce
    public HTTPS, bounded reads and no redirects.
    """
    if not target_channel(candidate) or excluded_metadata(candidate):
        raise ValueError("Channel outside logo scope")
    matching = [row for row in evidence_rows
                if row.get("observed_channel_id") == candidate.get("channel_id")
                and row.get("url_sha256") == digest_url(candidate["url"])]
    if len(matching) != 1:
        raise ValueError("Missing or conflicting publisher evidence")
    row = matching[0]
    logo = reviewed_logo(candidate, row)
    from v2.stage1_metadata_refresh import public_asset
    from urllib.parse import urlsplit
    if not public_asset(logo) or not public_asset(row["logo"]["official_source_url"]):
        raise ValueError("Unsafe logo source")
    if urlsplit(logo).hostname != urlsplit(row["logo"]["official_source_url"]).hostname:
        raise ValueError("Publisher host mismatch")
    data = read_asset(logo, 2_000_000, 8)
    if not isinstance(data, bytes) or not 0 < len(data) <= 2_000_000:
        raise ValueError("Invalid logo bytes")
    if checksum(data) != row["logo"]["content_sha256"]:
        raise ValueError("Publisher logo digest mismatch")
    verify_logo_image(data)
    return logo


def prepare_reviewed_new_channel(candidate, evidence_rows, *, read_asset):
    """Return reviewed metadata, not a publication authorization."""
    name = clean_new_name(candidate["name"])
    logo = discover_reviewed_logo(candidate, evidence_rows, read_asset=read_asset)
    return dict(candidate, name=name, logo=logo)


def verify_logo_image(data):
    """Dependency-free, bounded PNG validation. Other formats require Pillow."""
    if not isinstance(data, bytes) or not 0 < len(data) <= 2_000_000:
        raise ValueError("Invalid logo bytes")
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        import io
        try:
            from PIL import Image
        except ImportError as exc:
            raise ValueError("Non-PNG logo decoder unavailable") from exc
        with Image.open(io.BytesIO(data)) as image:
            if image.format not in {"JPEG", "WEBP", "GIF"} or not (
                1 <= image.width <= 4096 and 1 <= image.height <= 4096
            ):
                raise ValueError("Invalid logo image")
            image.verify()
        with Image.open(io.BytesIO(data)) as image:
            image.load()
        return
    import struct
    import zlib
    offset = 8
    chunks = []
    width = height = stride = 0
    ended = False
    while offset + 12 <= len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        end = offset + 12 + size
        if end > len(data):
            raise ValueError("Truncated PNG chunk")
        payload = data[offset + 8:end - 4]
        if zlib.crc32(kind + payload) != struct.unpack_from(">I", data, end - 4)[0]:
            raise ValueError("PNG CRC mismatch")
        if offset == 8 and kind != b"IHDR":
            raise ValueError("Missing PNG header")
        if kind == b"IHDR":
            if offset != 8 or size != 13:
                raise ValueError("Invalid PNG header")
            width, height, depth, color, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
            channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
            if not (1 <= width <= 4096 and 1 <= height <= 4096 and channels and depth == 8
                    and compression == filtering == interlace == 0):
                raise ValueError("Unsupported PNG encoding")
            stride = width * channels + 1
        elif kind == b"IDAT":
            chunks.append(payload)
        elif kind == b"IEND":
            if size or end != len(data):
                raise ValueError("Invalid PNG end")
            ended = True
            break
        elif kind[0] & 32 == 0:
            raise ValueError("Unsupported critical PNG chunk")
        offset = end
    if not ended or not chunks or not stride:
        raise ValueError("Incomplete PNG")
    decoder = zlib.decompressobj()
    expected = stride * height
    try:
        pixels = decoder.decompress(b"".join(chunks), expected + 1)
    except zlib.error as exc:
        raise ValueError("Invalid PNG compression") from exc
    if (len(pixels) != expected or not decoder.eof or decoder.unused_data
            or decoder.unconsumed_tail or any(pixels[i] > 4 for i in range(0, expected, stride))):
        raise ValueError("Invalid PNG pixels")


def prepare_bound_chat_command(client,command,expected_sha,locked,observations,secret,output,*,submit=False,confirmation_sha=None,confirmation_command_sha=None):
    """Explicit revision-bound chat submission; default is isolated preflight."""
    import re
    from v2.block2_owner_integration import parse_command
    if not isinstance(expected_sha,str) or not re.fullmatch(r"[a-f0-9]{64}",expected_sha):
        raise ValueError("Exact playlist digest required")
    parse_command(command,expected_sha)
    command_sha = checksum(command.encode("utf-8"))
    if type(submit) is not bool or (submit and (confirmation_sha!=expected_sha or confirmation_command_sha!=command_sha)):
        raise ValueError("Explicit revision-bound confirmation required")
    return prepare_chat_command(client,command,expected_sha,locked,observations,secret,output,submit=submit)

def pinned_logo_reader(address,limit,timeout):
    """Bounded public HTTPS image fetch without redirects or ambient credentials."""
    from v2.shared_url_safe_probe import vetted_target,PinnedHTTPS
    scheme,host,port,ip,path=vetted_target(address)
    if scheme!="https" or port!=443 or not 0<limit<=2_000_000 or not 0<timeout<=8:
        raise ValueError("Unsafe logo request")
    conn=PinnedHTTPS(host,port,ip,timeout)
    try:
        conn.request("GET",path,headers={"Accept":"image/*","Accept-Encoding":"identity","User-Agent":"MADSC55-TV-V2"})
        res=conn.getresponse()
        length=res.getheader("Content-Length")
        if res.status!=200 or res.getheader("Content-Encoding","identity").lower()!="identity" or (length is not None and (not length.isdecimal() or int(length)>limit)):
            raise ValueError("Unsafe logo response")
        data=res.read(limit+1)
        if not 0<len(data)<=limit or (length is not None and len(data)!=int(length)):
            raise ValueError("Incomplete logo response")
        return data
    finally:
        conn.close()

def production_reviewed_metadata(candidate,evidence_rows,*,read_asset=pinned_logo_reader):
    return prepare_reviewed_new_channel(candidate,evidence_rows,read_asset=read_asset)


def require_original_logo(address,requested,observations,*,read_asset=pinned_logo_reader):
    """Require independent publisher identity and exact image bytes for a manual add/logo edit."""
    matches=[r for r in observations or () if r.get("url")==address and r.get("url_sha256")==digest_url(address)
             and r.get("identity_evidence_verified") is True]
    if len(matches)!=1:
        raise ValueError("Unique independently reviewed channel required for original logo")
    row=matches[0]
    evidence=row.get("publisher_logo_evidence")
    if not isinstance(evidence,dict):
        raise ValueError("Original publisher logo evidence required")
    candidate=dict(row,country=row.get("origin"),channel_id=row.get("channel_id"))
    # Check the requested address before fetching any bytes.
    if reviewed_logo(candidate,evidence)!=requested:
        raise ValueError("Requested logo differs from original publisher logo")
    return discover_reviewed_logo(candidate,[evidence],read_asset=read_asset)


REPAIR_OPERATIONS = frozenset({"video", "audio", "name", "logo"})

def prepare_existing_turkish_repair(raw, state, env, request, evidence, *, deleted, dedup, secret, locked_inventory):
    """OWNER-bound, read-only repair intent for one existing Turkish TV occurrence.

    Never calls a media/metadata reader, discovery, publication or archive writer.
    Broken AV need not already be healthy; identity, origin and clear-stream
    evidence must nevertheless be independently verified and exact-record bound.
    A later executor needs separate approval and must revalidate this scope.
    """
    from v2.channel_command_engine import key
    from v2.playlist_parts_manager import category
    from v2.active_target_tv_audit import ACTIVE, BACKUP, TURK_ARCHIVE
    from v2.discover import entries, excluded_claim
    from v2.owner_metadata_filter import excluded_record
    from v2.shared_url_identity import normalized_url, url_hashes
    from v2.clear_stream_policy import clear_verified
    from v2.package_a_transaction import authenticated_blocks, mandatory_category_blocks
    from v2.mpts_program_evidence import record_program
    expected = {"GITHUB_REPOSITORY":"Madsc55/MADSC55-TV-V2", "GITHUB_ACTOR":"Madsc55",
                "GITHUB_TRIGGERING_ACTOR":"Madsc55", "GITHUB_EVENT_NAME":"workflow_dispatch",
                "GITHUB_REF":"refs/heads/main"}
    if any(env.get(k)!=v for k,v in expected.items()):
        raise ValueError("Explicit OWNER repair context required")
    plan=state["owner_system_first_plan_20261208"]
    if plan.get("existing_turkish_repair_enabled") is not True:
        raise ValueError("Existing Turkish repair disabled")
    if any(plan.get(k) is not False for k in ("channel_search_enabled","channel_transfer_enabled",
            "section2_enabled","scheduler_enabled","repair_publication_enabled")):
        raise ValueError("Other production holds must remain closed")
    if not isinstance(request,dict) or set(request)!={"playlist_sha256","position","record_sha256","operations"}:
        raise ValueError("Exact repair request required")
    if not isinstance(raw,bytes) or request["playlist_sha256"]!=checksum(raw):
        raise ValueError("Stale repair revision")
    operations=request["operations"]
    if (not isinstance(operations,list) or not operations or
            any(not isinstance(op,str) or op not in REPAIR_OPERATIONS for op in operations)
            or len(set(operations))!=len(operations)):
        raise ValueError("Unsupported repair operation")
    records=split_records(raw)[1]
    pos=request["position"]
    if type(pos) is not int or not 1<=pos<=len(records):
        raise ValueError("Invalid existing record position")
    record=records[pos-1]
    if checksum(record)!=request["record_sha256"] or key(category(record)) not in ACTIVE|{BACKUP,TURK_ARCHIVE}:
        raise ValueError("Protected or stale repair record")
    parsed=list(entries(record.decode("utf-8")))
    if len(parsed)!=1 or excluded_record(record) or excluded_claim(parsed[0]):
        raise ValueError("Excluded repair metadata")
    row=parsed[0]
    address=record_url(record)
    identity=normalized_url(address)
    if not identity or row["url"]!=address:
        raise ValueError("Invalid repair URL")
    # Keep multiplex/program identities and shared URL occurrences out of this
    # ordinary repair boundary, even when the sibling is in a protected group.
    if record_program(record) is not None or any(
            normalized_url(record_url(other))==identity for i,other in enumerate(records,1) if i!=pos):
        raise ValueError("Shared URL or MPTS repair requires separate program authorization")
    if (not isinstance(evidence,dict) or evidence.get("record_sha256")!=checksum(record)
            or evidence.get("url")!=address or evidence.get("url_sha256")!=digest_url(address)
            or evidence.get("origin")!="TR" or evidence.get("origin_review_verified") is not True
            or evidence.get("identity_evidence_verified") is not True
            or excluded_metadata(evidence) or not clear_verified(evidence)):
        raise ValueError("Independent clear Turkish identity evidence required")
    if row.get("country") and row["country"].upper()!="TR":
        raise ValueError("Conflicting origin metadata")
    if row.get("language") and not target_channel({"country":"TR","language":row["language"]}):
        raise ValueError("Conflicting language metadata")
    blocked=authenticated_blocks(deleted,dedup,secret)|mandatory_category_blocks(locked_inventory)
    if url_hashes(address)&blocked:
        raise ValueError("Protected repair URL")
    return {"status":"REPAIR_INTENT_PREPARED","playlist_sha256":checksum(raw),
            "position":pos,"record_sha256":checksum(record),"operations":list(operations),
            "url_sha256":digest_url(address),"live_repair_started":False,
            "playlist_modified":False,"publication_authorized":False,
            "discovery_enabled":False,"scheduler_enabled":False}
