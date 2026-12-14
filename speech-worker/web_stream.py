"""Local streaming gateway. Never log speech or credentials."""
import asyncio
import urllib.error
import urllib.request
from fastapi import FastAPI
import gemini_gateway
import hotkey_gateway
from hotkey_hub import HotkeyHub

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
ALLOWED_ORIGINS = {'http://127.0.0.1:5173'}
hotkeys = HotkeyHub()


def token_valid(token):
    if not isinstance(token, str) or len(token) > 128:
        return False
    request = urllib.request.Request('http://127.0.0.1:8081/api/v1/languages/gemini-directions', headers={'X-Local-Token': token})
    try:
        with urllib.request.urlopen(request, timeout=8) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


gemini_gateway.register(app, token_valid, ALLOWED_ORIGINS)
hotkey_gateway.register(app, token_valid, ALLOWED_ORIGINS, hotkeys)


@app.on_event('startup')
async def start_hotkeys():
    hotkeys.configure(asyncio.get_running_loop())


@app.on_event('shutdown')
async def stop_hotkeys():
    hotkeys.stop()


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8766, access_log=False, ws_max_size=12000, ws_max_queue=4)
