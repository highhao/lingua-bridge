"""Shared local WebSocket origin and host checks."""

LOCAL_STREAM_HOST = '127.0.0.1:8766'


def is_allowed_connection(headers, allowed_origins):
    return (
        headers.get('origin') in allowed_origins
        and headers.get('host') == LOCAL_STREAM_HOST
    )
