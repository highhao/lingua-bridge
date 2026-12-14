import test from 'node:test';
import assert from 'node:assert/strict';
import { choices, pick, microphoneConstraints } from '../src/domain/deviceChoices.js';

test('separates the physical mic, headphones and cable; never silently replaces a saved device', () => {
  const d = (deviceId, label) => ({ deviceId, label });
  const { mic, ears, cable } = choices([d('1','CABLE Output'),d('2','USB Mic'),d('3','Loopback'),d('4','立體聲混音')],
    [d('default','Default'),d('3','CABLE Input'),d('4','Speakers'),d('5','耳機')]);
  assert.deepEqual(mic.map(x=>x.deviceId), ['2']);
  assert.equal(pick(ears,'',/耳機/),'5');
  assert.equal(pick(ears,'4',/耳機/),'4');
  assert.equal(pick(ears,'lost',/耳機/),'');
  assert.deepEqual(cable.map(x=>x.deviceId), ['3']);
});

import { validateOutput } from '../src/domain/outputRouting.js';

test('Windows Pack46 localized speakers route only to outbound; 16 Ch is excluded', () => {
  const device = (deviceId, label) => ({ deviceId, label });
  const cable = device('vb', '喇叭 (VB-Audio Virtual Cable)');
  const multi = device('16', 'CABLE In 16 Ch (VB-Audio Virtual Cable)');
  const real = device('real', '喇叭 (Realtek Audio)');
  const { ears, cable: destinations } = choices([], [real, multi, cable]);
  assert.deepEqual(ears, [real]);
  assert.deepEqual(destinations, [cable]);
  assert.equal(validateOutput('OUTBOUND', cable), '');
  assert.ok(validateOutput('OUTBOUND', real));
  assert.ok(validateOutput('OUTBOUND', multi));
  for (const route of ['INBOUND', 'PREVIEW']) {
    assert.ok(validateOutput(route, cable));
    assert.ok(validateOutput(route, multi));
  }
});
test('speech capture requests reduced filtering without replacing the selected mic', () => {
  assert.deepEqual(microphoneConstraints('mic-1').audio, {
    deviceId: { exact: 'mic-1' }, echoCancellation: { ideal: true }, noiseSuppression: { ideal: false }
  });
  assert.deepEqual(microphoneConstraints('').audio, { echoCancellation: { ideal: true }, noiseSuppression: { ideal: false } });
});
