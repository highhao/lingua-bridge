import test from 'node:test';
import assert from 'node:assert/strict';
import { createPcmPlayback } from '../src/domain/pcmPlayback.js';

test('queues PCM and stops rather than accumulating stale audio', () => {
  let overload = 0;
  const pending = [];
  const started = [];
  const stopped = [];
  const context = {
    currentTime: 0,
    destination: {},
    createBuffer: (_, length, rate) => ({ duration: length / rate, getChannelData: () => new Float32Array(length) }),
    createBufferSource: () => ({ connect() {}, disconnect() {}, start: value => started.push(value), stop: () => stopped.push(true) }),
  };
  const playback = createPcmPlayback(() => context, () => { overload++; }, value => pending.push(value));
  playback.play(new Int16Array(96000).fill(300).buffer);
  playback.play(new Int16Array(1).buffer);
  assert.deepEqual(started, [0]);
  assert.equal(overload, 1);
  playback.clear();
  assert.equal(stopped.length, 1);
  assert.deepEqual(pending, [true, false]);
  playback.play(new Int16Array(1).buffer);
  assert.equal(started.length, 2);
});

test('silent frames preserve timing without claiming audible playback', () => {
  const pending = [], nodes = [];
  const context = {
    currentTime: 0,
    destination: {},
    createBuffer: (_, length, rate) => ({ duration: length / rate, getChannelData: () => new Float32Array(length) }),
    createBufferSource() {
      const player = { connect() {}, disconnect() {}, start(time) { this.time = time; } };
      nodes.push(player);
      return player;
    }
  };
  const playback = createPcmPlayback(() => context, assert.fail, value => pending.push(value));
  playback.play(new Int16Array(2400).buffer);
  assert.deepEqual(pending, []);
  playback.play(Int16Array.of(-500).buffer);
  playback.play(Int16Array.of(1).buffer);
  assert.equal(nodes[1].time, 0.1);
  nodes[1].onended();
  assert.deepEqual(pending, [true, false]);
});
