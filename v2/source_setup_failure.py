"""Classify fixed source setup failures without echoing network error text."""
import socket
import ssl
import urllib.error
from http.client import HTTPException

from v2.shared_url_safe_probe import SafeFetchError


def setup_failure_reason(error):
    if isinstance(error, urllib.error.URLError):
        error = error.reason
    if isinstance(error, SafeFetchError):
        return "DNS_UNVERIFIED" if str(error) == "DNS_UNVERIFIED" else "NETWORK_POLICY_BLOCKED"
    if isinstance(error, socket.gaierror):
        return "DNS_UNVERIFIED"
    if isinstance(error, TimeoutError):
        return "NETWORK_TIMEOUT"
    if isinstance(error, ssl.SSLError):
        return "TLS_FAILED"
    if isinstance(error, OSError):
        return "CONNECTION_FAILED"
    if isinstance(error, HTTPException):
        return "HTTP_PROTOCOL_ERROR"
    if isinstance(error, (ValueError, TypeError)):
        return "RESPONSE_NOT_VERIFIED"
    return "READ_NOT_VERIFIED"
