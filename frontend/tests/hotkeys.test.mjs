import test from 'node:test';
import assert from 'node:assert/strict';
import { useVoiceHotkeys } from '../src/composables/useVoiceHotkeys.js';

test('toggle only active output, stop both, ignore stale commands', async () => {
  let socket;
  globalThis.location = { host: 'localhost' };
  globalThis.window = new EventTarget();
  globalThis.WebSocket = class { constructor() { socket = this; } close() {} };
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ token: 'test' }) });
  const state = { value: 'STOPPED' };
  const calls = [];
  window.addEventListener('voice-emergency-stop', () => calls.push('stop'));
  const keys = useVoiceHotkeys({ value: 'OUTBOUND' }, state,
    () => calls.push('original'), () => calls.push('translated'));
  await keys.enableHotkeys();
  const send = data => socket.onmessage({ data: JSON.stringify(data) });
  send({ type: 'HOTKEY_STATUS', status: 'READY' });
  const toggle = () => send({ type: 'HOTKEY', action: 'TOGGLE_OUTPUT' });
  for (const mode of ['STOPPED', 'CONNECTING', 'LOADING', 'RUNNING', 'ORIGINAL']) {
    state.value = mode;
    toggle();
  }
  send({ type: 'HOTKEY', action: 'STOP_ALL' });
  keys.disableHotkeys();
  toggle();
  assert.deepEqual(calls, ['original', 'translated', 'stop']);
});
