import test from 'node:test';
import assert from 'node:assert/strict';
import { callCaptions } from '../src/domain/captions.js';

test('local captions retain Mandarin independently of outbound mode', () => {
  const receive = { originalDisplay: 'Good morning', translatedDisplay: '早安' };
  const send = { originalDisplay: '你好', translatedDisplay: 'Hello' };
  for (const state of ['RUNNING', 'ORIGINAL', 'CONNECTING', 'STOPPED']) {
    send.state = state;
    assert.deepEqual(callCaptions(send, receive, false).map(row => row.text), ['早安','你好']);
    assert.deepEqual(callCaptions(send, receive, true).map(row => row.text), ['Good morning','你好']);
  }
  receive.translatedDisplay = '';
  assert.equal(callCaptions(send, receive, false)[0].text, '');
});
