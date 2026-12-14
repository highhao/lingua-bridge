"""Only stable public codes cross the browser boundary."""
from enum import Enum


class StreamError(str, Enum):
    LIMIT = 'GEMINI_LIMIT'
    ACCESS = 'GEMINI_ACCESS'
    MODEL = 'GEMINI_MODEL'
    BUSY = 'GEMINI_UNAVAILABLE'
    TIMEOUT = 'STREAM_TIMEOUT'
    NETWORK = 'STREAM_NETWORK'
    UNKNOWN = 'STREAM_FAILED'


def public_error(error):
    response = getattr(error, 'response', None)
    code = getattr(response, 'status_code', None) or getattr(error, 'code', None)
    # Live SDK sometimes wraps a provider status in a WebSocket close reason.
    detail = str(error).lower()
    if code == 429 or any(tag in detail for tag in ('resource_exhausted', 'quota exceeded', 'rate limit exceeded')):
        return StreamError.LIMIT
    if code in (401, 403) or any(tag in detail for tag in ('api_key_invalid', 'permission_denied', 'api key not valid')):
        return StreamError.ACCESS
    if code == 404:
        return StreamError.MODEL
    if code in (500, 502, 503, 1013):
        return StreamError.BUSY
    if isinstance(error, TimeoutError) or code in (408, 504):
        return StreamError.TIMEOUT
    if isinstance(error, OSError) or code == 1006:
        return StreamError.NETWORK
    return StreamError.UNKNOWN
