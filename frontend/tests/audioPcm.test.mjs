import test from 'node:test';
import assert from 'node:assert/strict';
import { encodePcmWav } from '../src/domain/audioPcm.js';

test('recording produces a mono 16 kHz PCM WAV with bounded samples', () => {
  const data = new DataView(encodePcmWav(new Float32Array([-2, 0, 2])));
  assert.equal(data.getUint32(24, true), 16000);
  assert.equal(data.getUint16(22, true), 1);
  assert.equal(data.getUint16(34, true), 16);
  assert.equal(data.getInt16(44, true), -32768);
  assert.equal(data.getInt16(48, true), 32767);
  assert.equal(data.byteLength, 50);
});
test('empty and recordings beyond ten seconds are rejected', () => {
  assert.throws(() => encodePcmWav(new Float32Array(0)));
  assert.throws(() => encodePcmWav(new Float32Array(160001)));
});
