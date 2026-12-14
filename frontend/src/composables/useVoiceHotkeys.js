import { ref } from 'vue';
import { sessionApi } from '../api/sessionApi.js';

export function useVoiceHotkeys(direction, state, startOriginal, startTranslation) {
  const hotkeyStatus = ref('DISABLED');
  let socket;
  let version = 0;

  function handleEvent(payload) {
    if (payload.type === 'HOTKEY_STATUS') {
      hotkeyStatus.value = payload.status;
      return;
    }
    if (payload.type !== 'HOTKEY') return;
    if (payload.action === 'STOP_ALL') {
      window.dispatchEvent(new Event('voice-emergency-stop'));
      return;
    }
    if (payload.action !== 'TOGGLE_OUTPUT' || hotkeyStatus.value !== 'READY') return;
    if (state.value === 'RUNNING') void startOriginal();
    else if (state.value === 'ORIGINAL') startTranslation();
  }

  async function enableHotkeys() {
    if (socket || direction.value !== 'OUTBOUND' || hotkeyStatus.value === 'CONNECTING') return;
    const current = ++version;
    hotkeyStatus.value = 'CONNECTING';
    try {
      const token = await sessionApi.localToken();
      if (current !== version) return;
      const connection = new WebSocket(`ws://${location.host}/hotkey-ws`);
      socket = connection;
      connection.onopen = () => {
        if (current === version) connection.send(JSON.stringify({ token }));
      };
      connection.onmessage = event => {
        if (current === version) handleEvent(JSON.parse(event.data));
      };
      connection.onclose = () => {
        if (current !== version) return;
        socket = null;
        hotkeyStatus.value = 'FAILED';
      };
    } catch {
      if (current === version) hotkeyStatus.value = 'FAILED';
    }
  }

  function disableHotkeys() {
    version++;
    socket?.close();
    socket = null;
    hotkeyStatus.value = 'DISABLED';
  }

  return { hotkeyStatus, enableHotkeys, disableHotkeys };
}
