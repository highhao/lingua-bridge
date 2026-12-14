import test from 'node:test';
import assert from 'node:assert/strict';
import { createListening } from '../src/domain/listening.js';
import { cableCapture } from '../src/domain/deviceChoices.js';

test('translation-only route has no original source even on toggle', () => {
  const played = [];
  const gate = createListening({ play: data => played.push(data), clear() {} });
  gate.attach(null, { destination: {} }, true);
  assert.equal(gate.toggle(), false);
  gate.play('translated');
  gate.clear();
  gate.play('late');
  assert.deepEqual(played, ['translated']);
});

test('monitor requires a unique explicit virtual microphone', () => {
  const mic = { deviceId: 'mic', label: 'Headset' };
  const cable = { deviceId: 'out', label: '麥克風 (VB-Audio Virtual Cable)' };
  const alias = { deviceId: 'default', label: 'CABLE Output' };
  assert.equal(cableCapture([mic, alias]), null);
  assert.equal(cableCapture([alias, mic, cable]), cable);
  assert.equal(cableCapture([cable, { deviceId: 'other', label: 'CABLE Output' }]), null);
});
