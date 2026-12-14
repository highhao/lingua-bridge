import { onMounted, onUnmounted, ref } from 'vue';
import { sessionApi } from '../api/sessionApi.js';
import { selectAvailableLanguage } from '../domain/languagePreference.js';

export function useSession() {
  const language = ref('');
  const languages = ref([]);
  const sourceLanguages = ref([]);
  const languagesLoading = ref(true);
  const session = ref(null);
  const message = ref('');
  const busy = ref(false);
  const audio = ref(null);
  const result = ref(null);
  let controller;

  async function refreshLanguages(force = false) {
    languagesLoading.value = true;
    try {
      const catalog = await sessionApi.languages(force);
      languages.value = catalog.targetLanguages;
      sourceLanguages.value = catalog.sourceLanguages;
      let saved = '';
      try { saved = localStorage.getItem('voice-target-language') || ''; } catch { /* optional preference */ }
      const desired = language.value || saved;
      const selected = selectAvailableLanguage(languages.value, desired);
      language.value = selected?.id || '';
      if (desired && selected?.id !== desired) message.value = '先前選擇的語言目前不可用，請重新確認。';
    } catch (error) {
      languages.value = [];
      language.value = '';
      message.value = '無法取得語言能力，請確認本機後端已啟動。';
    } finally { languagesLoading.value = false; }
  }

  function savePreference(value) {
    try { localStorage.setItem('voice-target-language', value); } catch { /* optional preference */ }
  }

  async function watchEvents() {
    controller?.abort();
    controller = new AbortController();
    try {
      const reader = (await sessionApi.events(controller.signal)).getReader();
      const decoder = new TextDecoder();
      let pending = '';
      while (true) {
        const chunk = await reader.read();
        if (chunk.done) break;
        pending += decoder.decode(chunk.value, { stream: true });
        let end;
        while ((end = pending.indexOf('\n\n')) >= 0) {
          const frame = pending.slice(0, end).replaceAll('\r', '');
          pending = pending.slice(end + 2);
          const event = frame.split('\n').find(line => line.startsWith('event:'));
          const data = frame.split('\n').find(line => line.startsWith('data:'));
          if (event?.slice(6).trim() === 'language' && data) {
            session.value = JSON.parse(data.slice(5).trim());
          }
        }
      }
    } catch (error) {
      if (error.name !== 'AbortError') message.value = '狀態連線中斷，請重新整理頁面';
    }
  }

  async function run(action) {
    busy.value = true;
    message.value = '';
    try {
      await action();
    } catch (error) {
      message.value = error.message;
    } finally {
      busy.value = false;
    }
  }

  function create() {
    return run(async () => {
      session.value = await sessionApi.create(language.value);
      savePreference(language.value);
      void watchEvents();
    });
  }
  function change() {
    return run(async () => {
      session.value = await sessionApi.change(session.value.id, language.value);
      savePreference(language.value);
    });
  }
  function close() {
    return run(async () => {
      await sessionApi.close(session.value.id);
      controller?.abort();
      session.value = null;
      result.value = null;
      audio.value = null;
    });
  }
  function setAudio(file) {
    audio.value = file;
    result.value = null;
  }
  function translate() {
    return run(async () => {
      if (!audio.value) throw new Error('請先選擇測試音檔');
      if (audio.value.size > 350000) throw new Error('音檔超過大小上限');
      result.value = await sessionApi.translate(session.value.id, audio.value);
    });
  }

  onMounted(() => { void refreshLanguages(); });
  onUnmounted(() => controller?.abort());
  return { language, languages, sourceLanguages, languagesLoading, refreshLanguages, session, message, busy, create, change, close, setAudio, translate, result };
}
