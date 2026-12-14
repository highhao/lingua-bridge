import test from 'node:test';
import assert from 'node:assert/strict';
import { callCaptions, formatCaption, updateLocalCaption } from '../src/domain/captions.js';

test('local captions retain Mandarin independently of outbound mode', () => {
  const receive = { originalDisplay: 'Good morning', translatedDisplay: '早安' };
  const send = { localDisplay: '你好', originalDisplay: '你好', translatedDisplay: 'Hello' };
  for (const state of ['RUNNING', 'ORIGINAL', 'CONNECTING', 'STOPPED']) {
    send.state = state;
    assert.deepEqual(callCaptions(send, receive, false).map(row => row.text), ['早安','你好']);
    assert.deepEqual(callCaptions(send, receive, true).map(row => row.text), ['Good morning','你好']);
  }
  receive.translatedDisplay = '';
  assert.equal(callCaptions(send, receive, false)[0].text, '');
});

test('mixed microphone speech and tab audio stay separate in both views', () => {
  const send = { originalDisplay: formatCaption("It's great.哈囉。Nice to meet you."), localDisplay: '真不錯\n哈囉。\n幸會' };
  const receive = { originalDisplay: 'Hello', translatedDisplay: '你好' };
  assert.deepEqual(callCaptions(send, receive, true).map(r => r.text), ['Hello', "It's great.\n哈囉。\nNice to meet you."]);
  assert.deepEqual(callCaptions(send, receive, false).map(r => r.text), ['你好', send.localDisplay]);
  assert.equal(formatCaption('3.14'), '3.14');
});

test('late local subtitle replaces the pending line in place', () => {
  const rows = [{ id: 1, text: '翻譯中' }, { id: 2, text: '哈囉' }];
  assert.deepEqual(updateLocalCaption(rows, { id: 1, text: '真不錯' }).map(r => r.text), ['真不錯', '哈囉']);
});
