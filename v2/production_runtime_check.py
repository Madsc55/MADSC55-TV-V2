"""Import-only runtime preflight. No stream access, publication, or archive IO."""
import argparse
import importlib
import socket
from unittest.mock import patch

PROFILES = {
    "active-audit": ("cryptography.hazmat.primitives.ciphers.aead", "yaml", "PIL.Image",
                     "fasttext", "faster_whisper", "av", "v2.active_target_tv_audit",
                     "v2.active_audit_media", "v2.final_ibo_identity_audit"),
    "discovery": ("cryptography", "yaml", "PIL.Image", "v2.package7_manual_discovery",
                  "v2.package7_production_proposal"),
    "quality-preflight": ("cryptography", "yaml", "PIL.Image", "v2.package8_workflow"),
    "quality": ("cryptography", "yaml", "PIL.Image", "faster_whisper", "av",
                "v2.package8_workflow"),
    "setup": ("cryptography", "yaml", "PIL.Image", "boto3", "v2.setup22_live_acceptance"),
    "owner": ("cryptography", "yaml", "PIL.Image", "v2.owner_turkic_live"),
    "parts": ("cryptography", "yaml", "PIL.Image", "v2.channel_command_engine",
              "v2.playlist_parts_manager"),
}

def check(profile, importer=importlib.import_module):
    if profile not in PROFILES:
        raise ValueError("Unknown runtime profile")
    missing = []
    def deny(*args, **kwargs):
        raise RuntimeError("Network forbidden during runtime preflight")
    with patch.object(socket.socket, "connect", deny), patch.object(socket, "getaddrinfo", deny):
        for module in PROFILES[profile]:
            try:
                importer(module)
            except Exception as exc:
                missing.append(f"{module}: {type(exc).__name__}")
    if missing:
        raise RuntimeError("Runtime import failure: " + "; ".join(missing))
    return len(PROFILES[profile])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", choices=sorted(PROFILES))
    args = parser.parse_args()
    print(f"Runtime imports verified: {args.profile} ({check(args.profile)})")

if __name__ == "__main__":
    main()
