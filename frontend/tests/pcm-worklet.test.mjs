import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';

test('stop flushes remaining samples before acknowledging completion', () => {
  let Processor;
  const posted = [];
  class Base { constructor() { this.port = { postMessage: data => posted.push(data), onmessage: null }; } }
  vm.runInNewContext(readFileSync(new URL('../public/pcm-worklet.js', import.meta.url), 'utf8'), {
    AudioWorkletProcessor: Base, sampleRate: 16000,
    registerProcessor: (_, type) => { Processor = type; }, Float32Array, Math,
  });
  const processor = new Processor();
  processor.process([[new Float32Array(100).fill(.5)]]);
  assert.equal(posted.length, 0);
  processor.port.onmessage({ data: 'FLUSH' });
  assert.equal(posted.length, 2);
  assert.equal(posted[0].audio.byteLength, 400);
  assert.equal(posted[1].flushed, true);
  assert.equal(processor.process([[new Float32Array(100)]]), false);
});
