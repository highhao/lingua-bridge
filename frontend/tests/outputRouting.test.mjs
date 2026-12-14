import test from 'node:test';
import assert from 'node:assert/strict';
import { bindOutput, validateOutput } from '../src/domain/outputRouting.js';

test('requires an explicit and direction-appropriate output device', () => {
  const cable = { label: 'CABLE Input (VB-Audio Virtual Cable)' };
  const headset = { label: 'Headphones' };
  assert.ok(validateOutput('OUTBOUND', undefined));
  assert.ok(validateOutput('INBOUND', { label: '' }));
  assert.ok(validateOutput('OUTBOUND', headset));
  assert.equal(validateOutput('OUTBOUND', cable), '');
  assert.ok(validateOutput('INBOUND', cable));
  assert.equal(validateOutput('INBOUND', headset), '');
});

test('preview blocks virtual and unresolved sinks, while Meet still requires a cable', () => {
  const ears = { deviceId: 'ears', label: 'Headphones' };
  assert.equal(validateOutput('PREVIEW', ears), '');
  assert.ok(validateOutput('OUTBOUND', ears));
  assert.ok(validateOutput('PREVIEW', { deviceId: 'c', label: 'CABLE Input' }));
  assert.ok(validateOutput('PREVIEW', { ...ears, deviceId: 'default' }));
  assert.ok(validateOutput('UNKNOWN', ears));
});

test('refuses a silent fallback to the system default output', async () => {
  await assert.rejects(bindOutput({ setSinkId() {}, sinkId: '' }, 'cable'));
  await bindOutput({ setSinkId(id) { this.sinkId = id; } }, 'cable');
});
