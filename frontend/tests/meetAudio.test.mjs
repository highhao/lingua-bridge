import test from 'node:test';
import assert from 'node:assert/strict';
import { requestMeetTab, suppressTabAudio } from '../src/domain/meetAudio.js';
import { appendCaption, formatCaption } from '../src/domain/captions.js';

test('request tab mute, verify applied setting and report unsupported capture', async () => {
  Object.defineProperty(navigator, 'mediaDevices', { configurable:true, value:{
    getDisplayMedia: options => options,
    getSupportedConstraints: () => ({ suppressLocalAudioPlayback:true }),
  }});
  assert.equal(requestMeetTab().audio.suppressLocalAudioPlayback, true);
  const settings = {};
  const track = { getSettings: () => settings, applyConstraints: c => Object.assign(settings,c) };
  assert.equal(await suppressTabAudio(track),true);
  assert.equal(await suppressTabAudio({getSettings:()=>({})}),false);
});

test('append streaming deltas, retain repeated words and decimal points, honor empty end signal', () => {
  let s = appendCaption('', {text:'Yes, yes. It is 3.5'});
  s = appendCaption(s, {text:' seconds'});
  s = appendCaption(s, {finished:true});
  s = appendCaption(s, {text:'Next.'});
  assert.equal(formatCaption(s),'Yes, yes.\nIt is 3.5 seconds\nNext.');
  assert.equal(formatCaption('你好。\n\n再見！'),'你好。\n再見！');
});
