import test from 'node:test';
import assert from 'node:assert/strict';
import { selectAvailableLanguage } from '../src/domain/languagePreference.js';
import { sessionApi } from '../src/api/sessionApi.js';

test('uses preferred language only when currently available', () => {
  const list = [{ id: 'EN', available: true }, { id: 'JA', available: false }];
  assert.equal(selectAvailableLanguage(list, 'JA').id, 'EN');
  assert.equal(selectAvailableLanguage(list, 'EN').id, 'EN');
  assert.equal(selectAvailableLanguage([{ id: 'JA', available: false }], 'JA'), null);
});

test('language catalog is reused and explicit refresh queries again', async () => {
  let catalogs = 0;
  globalThis.fetch = async url => ({
    ok: true,
    json: async () => url.endsWith('/bootstrap')
      ? { token: 'test-only' }
      : (catalogs++, { success: true, data: { targetLanguages: [] } }),
  });
  await sessionApi.languages();
  await sessionApi.languages();
  assert.equal(catalogs, 1);
  await sessionApi.languages(true);
  assert.equal(catalogs, 2);
});
