import { computed, reactive, ref, watch, onMounted, onUnmounted } from 'vue';
import { useGeminiStream } from './useGeminiStream.js';
import { choices, pick, readSettings, remember } from '../domain/deviceChoices.js';

export function useCall() {
  const send = reactive(useGeminiStream('OUTBOUND'));
  const receive = reactive(useGeminiStream('INBOUND'));
  const step = ref(1);
  const busy = ref(false);
  const sendOnly = ref(false);
  const active = ref(false);
  const note = ref('');
  const devices = computed(() => choices(send.microphones, send.outputs));
  const granted = computed(() => send.microphones.some(d => d.label));
  const ready = computed(() => send.direction && receive.direction);
  const live = computed(() => (sendOnly.value || receive.state === 'RUNNING') && ['RUNNING','ORIGINAL'].includes(send.state));
  const error = computed(() => note.value || send.message || receive.message);
  let started = false;

  function select(saved = {}) {
    send.microphone = pick(devices.value.mic, saved.mic, /headset|耳機/i);
    receive.outputDevice = pick(devices.value.ears, saved.ears, /headphone|headset|耳機/i);
    send.outputDevice = pick(devices.value.cable, saved.cable, /cable input/i);
  }

  async function scan(authorize = false) {
    if (busy.value || active.value) return;
    busy.value = true;
    note.value = send.message = receive.message = '';
    try {
      if (authorize) await send.authorizeDevices();
      await Promise.all([send.refreshMicrophones(), receive.refreshMicrophones()]);
      select({ mic: send.microphone, ears: receive.outputDevice, cable: send.outputDevice });
    } finally { busy.value = false; }
  }

  onMounted(async () => {
    const saved = readSettings();
    await scan();
    if (!active.value && saved.mic && saved.ears && saved.cable && granted.value) {
      select(saved);
      if (send.microphone && receive.outputDevice && send.outputDevice) step.value = 3;
      else note.value = '上次使用的裝置有變動，請重新確認。';
    }
  });

  function next() {
    note.value = '';
    if (step.value === 2) send.outputDevice ||= devices.value.cable[0]?.deviceId || '';
    step.value++;
  }

  function stop() {
    active.value = false;
    started = false;
    send.disableHotkeys();
    send.stop();
    receive.stop();
  }

  function start(only = false) {
    if (active.value || busy.value || !ready.value) return;
    if (!send.microphone || !receive.outputDevice || !send.outputDevice) {
      step.value = 1;
      note.value = '裝置有變動，請重新選擇。';
      return;
    }
    remember({ mic: send.microphone, ears: receive.outputDevice, cable: send.outputDevice });
    note.value = send.message = receive.message = '';
    sendOnly.value = only === true;
    active.value = true;
    if (sendOnly.value) {
      started = true;
      void send.start({ translatedOnly: true });
      return;
    }
    void receive.start();
    void send.enableHotkeys();
  }

  watch([() => receive.state, () => send.state, active], ([incoming, outgoing]) => {
    if (!active.value) return;
    if ((!sendOnly.value && incoming === 'STOPPED') || (started && outgoing === 'STOPPED')) {
      if (!error.value) note.value = '通話已停止，可重新分享 Meet 分頁。';
      stop();
    } else if (!started && incoming === 'RUNNING') {
      started = true;
      void send.start();
    }
  });

  function toggle() {
    if (!live.value || sendOnly.value) return;
    if (send.state === 'ORIGINAL') send.startTranslation();
    else void send.startOriginal();
  }

  function silence() {
    if (active.value) stop();
  }
  onMounted(() => window.addEventListener('voice-emergency-stop', silence));
  onUnmounted(() => window.removeEventListener('voice-emergency-stop', silence));
  return { send, receive, sendOnly, step, busy, active, devices, granted, ready, live, error, scan, next, start, stop, toggle };
}
