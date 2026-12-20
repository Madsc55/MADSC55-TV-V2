"""Metadata-only exclusion predicates; never request a stream."""
import re
import unicodedata
from urllib.parse import urlsplit

TARGET={"TR","CY-NORTH","AZ","TM","KZ","UZ","KG"}
TURKISH_LANGUAGES = {"tr", "tur", "turkish", "türkçe", "tr-tr", "tr-cy"}
# Catalogue metadata may use ISO codes, regional tags or explicit language
# names. These aliases apply only inside a known target country; foreign
# diaspora still requires Turkish metadata under TURKISH_LANGUAGES.
TARGET_LANGUAGES = TURKISH_LANGUAGES | {
    "az", "aze", "az-az", "azerbaijani", "azeri", "azerice", "azərbaycan", "azərbaycanca",
    "tk", "tuk", "tk-tm", "turkmen", "türkmen", "türkmence", "türkmençe",
    "kk", "kaz", "kk-kz", "kazakh", "kazakça", "қазақша",
    "uz", "uzb", "uz-uz", "uzbek", "özbekçe", "o‘zbekcha",
    "ky", "kir", "ky-kg", "kyrgyz", "kırgızca", "кыргызча",
}


def only_target_languages(value, allowed):
    if isinstance(value, str):
        value = re.split(r"[,;|\s]+", value.strip())
    return isinstance(value, (list, tuple, set)) and bool(value) and all(
        isinstance(code, str) and code.casefold().strip() in allowed for code in value
    )


def target_channel(row):
    """Use stated languages before the catalogue's country-only fallback."""
    if not isinstance(row, dict):
        return False
    country = row.get("country")
    if country is not None and not isinstance(country, str):
        return False
    target_origin = isinstance(country, str) and country in TARGET
    languages = row.get("languages")
    if languages is None or languages == [] or languages == "":
        languages = row.get("language")
    if languages is not None and not isinstance(languages, (str, list, tuple, set)):
        return False
    if languages:
        return only_target_languages(languages, TARGET_LANGUAGES if target_origin else TURKISH_LANGUAGES)
    return target_origin



def valid_stream_url(value):
    """Validate metadata syntax only; network access requires separate checks."""
    if not isinstance(value, str) or not value or "\\" in value or any(
        c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value
    ):
        return False
    try:
        parts = urlsplit(value)
        return bool(parts.scheme in ("http", "https") and parts.hostname
                    and parts.username is None and parts.password is None
                    and parts.port != 0)
    except ValueError:
        return False


def eligible_catalogue_channel(index, url):
    """Return one current, well-formed TV identity for this exact catalogue URL.

    Country/language and independent publisher proof are separate decisions.
    """
    if not valid_stream_url(url):
        return None
    claims = index[1].get(url, ())
    if len(claims) != 1:
        return None
    channel_id, _ = next(iter(claims))
    rows = index[0].get(channel_id, ())
    if len(rows) != 1:
        return None
    row = rows[0]
    name = row.get("name")
    if (not isinstance(name, str) or not name.strip()
            or row.get("is_nsfw") or row.get("closed")
            or row.get("replaced_by") or excluded_metadata(row)):
        return None
    return row


def normalized(value):
    text = unicodedata.normalize("NFKD", str(value or "").casefold().replace("ı","i"))
    return "".join(c for c in text if not unicodedata.combining(c))

RADIO = re.compile(r"(?<![a-z0-9])(?:radio|radyo|radiyo|radiya|radiosu|radiolari|fm|audio.only|ses.yayini)(?![a-z0-9])")
ENCRYPTED = re.compile(r"(?<![a-z0-9])(?:encrypted|scrambled|sifreli|drm|widevine|playready|clearkey|biss)(?![a-z0-9])")
NON_TV_TYPES = {"radio","audio","audio_only","audio-only","radyo","non_tv","non-tv"}

def flagged(value):
    """Treat common metadata encodings of true alike, without truthy strings."""
    return (value is True or (type(value) is int and value == 1) or
            (isinstance(value, str) and value.strip().casefold() in {"1", "true", "yes"}))

def excluded_metadata(row):
    if not isinstance(row, dict):
        return True
    if any(flagged(row.get(k)) for k in ("encrypted","tvg_encrypted","tvg-encrypted","drm","drm_protected","drm-protected","is_radio","is-radio","radio","tvg-radio","audio_only","audio-only","policy_excluded")):
        return True
    if normalized(row.get("encryption_status")) in {"encrypted","drm","hls_encryption_declared"}:
        return True
    if normalized(row.get("classification")) in {"encrypted_hls_unsupported","drm_protected","radio","audio_only","non_tv"}:
        return True
    if any(normalized(row.get(k)) in NON_TV_TYPES for k in ("type","media_type","tvg_type")):
        return True
    categories = row.get("categories") or []
    if isinstance(categories,str):
        categories = re.split(r"[,;|]",categories)
    if not isinstance(categories, (list, tuple, set)):
        return True
    if any(normalized(v).strip() in NON_TV_TYPES or RADIO.search(normalized(v)) or ENCRYPTED.search(normalized(v)) for v in categories):
        return True
    label = normalized(" ".join(str(row.get(k) or "") for k in ("name","tvg_name","tvg_id")))
    return bool(RADIO.search(label) or ENCRYPTED.search(label))

def excluded_record(record):
    text = record.decode("utf-8")
    head = text.splitlines()[0]
    def attr(name):
        match = re.search(r'(?<![\w-])'+re.escape(name)+r'="([^"]*)"',head,re.I)
        return match.group(1) if match else ""
    if any(flagged(attr(k)) for k in ("radio","tvg-radio","encrypted","drm")):
        return True
    if re.search(r"(?im)^#(?:kodiprop|extvlcopt):.*(?:license|key-system|decryption|drm)",text):
        return True
    return excluded_metadata({"name":head.rsplit(",",1)[-1],"tvg_name":attr("tvg-name"),"tvg_id":attr("tvg-id"),
                              "type":attr("tvg-type"),"media_type":attr("media-type")})
