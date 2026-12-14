import test from 'node:test';
import assert from 'node:assert/strict';
import { streamError, createAudioMonitor } from '../src/domain/streamStatus.js';

test('unknown errors cannot leak provider details', () => {
  assert.match(streamError('GEMINI_LIMIT'), /配額/);
  assert.doesNotMatch(streamError('sensitive'), /sensitive/);
});
test('distinguishes no frames, low volume and missing transcript', () => {
  const monitor = createAudioMonitor(0);
  assert.match(monitor.check(4100), /封包/);
  monitor.frame(0, 8100);
  assert.match(monitor.check(8100), /音量/);
  monitor.frame(.2, 9000);
  monitor.frame(.1, 19100);
  assert.match(monitor.check(19100), /字幕/);
  monitor.caption();
  assert.equal(monitor.check(19100), '');
});
