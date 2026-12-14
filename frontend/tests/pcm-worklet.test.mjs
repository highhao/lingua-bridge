import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';

function setup(options) {
  let Processor;
  const posted = [];
  class Base { constructor() { this.port = { postMessage: (data, transfer) => posted.push(structuredClone(data, { transfer })), onmessage: null }; } }
  vm.runInNewContext(readFileSync(new URL('../public/pcm-worklet.js', import.meta.url), 'utf8'), {
    AudioWorkletProcessor: Base, sampleRate: 16000,
    registerProcessor: (_, type) => { Processor = type; }, Float32Array, Math,
  });
  return { processor: new Processor(options), posted };
}

test('stop flushes remaining samples before acknowledging completion', () => {
  const { processor, posted } = setup();
  processor.process([[new Float32Array(100).fill(.5)]]);
  assert.equal(posted.length, 0);
  processor.port.onmessage({ data: 'FLUSH' });
  assert.equal(posted.length, 2);
  assert.equal(posted[0].audio.byteLength, 400);
  assert.equal(posted[1].flushed, true);
  assert.equal(processor.process([[new Float32Array(100)]]), false);
});

test('quiet onsets survive repeated pauses without a flush or restart', () => {
  const { processor, posted } = setup();
  const input = new Float32Array(16000 * 16);
  // Three quiet attacks after 3, 5 and 7 seconds, crossing packet boundaries.
  for (const start of [48001, 128000, 240127]) {
    input.fill(0.001, start, start + 160);
    input.fill(0.25, start + 160, start + 1600);
  }
  for (let i = 0; i < input.length; i += 128) {
    processor.process([[input.subarray(i, i + 128)]]);
  }
  let offset = 0;
  for (const { audio } of posted) {
    const frame = new Float32Array(audio);
    assert.deepEqual(frame, input.subarray(offset, offset + frame.length));
    offset += frame.length;
  }
  assert.equal(offset, input.length);
});

test('outbound delivers every 80 ms while other routes retain 160 ms', () => {
  const fast = setup({ processorOptions: { fastOutbound: true } });
  const normal = setup();
  const input = Float32Array.from({ length: 2560 }, (_, i) => i / 2560);
  for (let i = 0; i < input.length; i += 128) {
    for (const { processor } of [fast, normal]) processor.process([[input.subarray(i, i + 128)]]);
    if (i === 1152) {
      assert.equal(fast.posted.length, 1);
      assert.equal(normal.posted.length, 0);
    }
  }
  assert.equal(normal.posted.length, 1);
  assert.equal(fast.posted.length, 2);
  fast.posted.forEach(({ audio }, i) =>
    assert.deepEqual(new Float32Array(audio), input.slice(i * 1280, (i + 1) * 1280)));
});

test('transferring PCM buffers keeps both directions alive for 8 seconds', () => {
  for (const fastOutbound of [true, false]) {
    const { processor, posted } = setup({ processorOptions: { fastOutbound } });
    const block = new Float32Array(128).fill(.25);
    for (let i = 0; i < 1000; i++) processor.process([[block]]);
    assert.equal(posted.length, fastOutbound ? 100 : 50);
    assert.ok(posted.every(frame => frame.audio.byteLength === (fastOutbound ? 5120 : 10240)));
  }
});
