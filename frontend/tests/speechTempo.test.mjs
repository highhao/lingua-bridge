import test from 'node:test';
import assert from 'node:assert/strict';
import { shortenQueuedSpeech } from '../src/domain/speechTempo.js';

const tone = Int16Array.from({ length: 24000 }, (_, i) => Math.round(9000 * Math.sin(2 * Math.PI * 180 * i / 24000)));

test('first packet and low buffer stay unchanged', () => {
  for (const depth of [0, 0.04, 0.06]) assert.equal(shortenQueuedSpeech(tone, depth), tone);
  const tiny = tone.slice(0, 300);
  assert.equal(shortenQueuedSpeech(tiny, 1), tiny);
});

test('queued speech shortens while maintaining fundamental frequency and packet edges', () => {
  const output = shortenQueuedSpeech(tone, 1);
  const speed = tone.length / output.length;
  const cycles = output.reduce((n, v, i) => n + (v > 0 && output[i - 1] <= 0), 0);
  const hz = cycles * 24000 / output.length;
  assert.ok(speed > 1.10 && speed < 1.23, String(speed));
  assert.ok(Math.abs(hz - 180) < 3, String(hz));
  assert.equal(output[0], tone[0]);
  assert.equal(output.at(-1), tone.at(-1));
});

test('compression does not consume the last 60 ms of queued audio', () => {
  const output = shortenQueuedSpeech(tone, 0.08);
  assert.ok(tone.length - output.length <= 480);
  assert.ok(output.length < tone.length);
});
