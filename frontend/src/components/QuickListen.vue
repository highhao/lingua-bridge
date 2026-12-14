<script setup>
import { computed, onUnmounted, ref, watch } from 'vue';
import CallCaptions from './CallCaptions.vue';
import { useGeminiStream } from '../composables/useGeminiStream.js';
import { useTestTone } from '../composables/useTestTone.js';
import { choices, pick, readSettings } from '../domain/deviceChoices.js';

const emit = defineEmits(['meet']);
const { directions, direction, directionsLoading, loadDirections, outputs, outputDevice,
  microphones, microphone, authorizeDevices, state, message, hint, audioLevel, start, stop,
  originalDisplay, translatedDisplay, pendingAudio, audioArrived, receivedAudio } = useGeminiStream('', { preview: true });
const devices = computed(() => choices(microphones.value, outputs.value));
const active = computed(() => state.value !== 'STOPPED');
const { toneError, testSound } = useTestTone(() => outputDevice.value, active);
const saved = readSettings();
watch(devices, ({ mic, ears }) => {
  if (active.value) return;
  microphone.value ||= pick(mic, saved.mic, /headset|耳機/i);
  outputDevice.value ||= pick(ears, saved.ears, /headset|headphone|耳機|耳麥/i);
}, { flush: 'sync' });
const status = computed(() => {
  if (state.value !== 'RUNNING') return '正在連線…';
  const output = devices.value.ears.find(d => d.deviceId === outputDevice.value)?.label || '所選裝置';
  if (pendingAudio.value) return `已將譯音排入播放，輸出至 ${output}。`;
  if (receivedAudio.value) return `播放佇列已清空。若沒聽到聲音，請檢查 ${output} 的音量與分頁靜音。`;
  if (audioArrived.value) return '已收到音訊，目前只有靜音或極低音量。';
  if (translatedDisplay.value) return '已收到譯文，尚未收到音訊。';
  if (originalDisplay.value) return '已辨識原文，等待翻譯。';
  return '請說話，等聽完譯音再按停止。';
});
const captionDirection = ref('');
const busy = ref(false);
let disposed = false;
onUnmounted(() => { disposed = true; });
const labels = { OUTBOUND: '說中文，聽英文', INBOUND: '說英文，聽中文' };

async function listen() {
  busy.value = true;
  message.value = '';
  try {
    const needsSelection = !devices.value.ears.length;
    await authorizeDevices();
    if (disposed || message.value) return;
    microphone.value ||= pick(devices.value.mic, '', /headset|耳機/i);
    outputDevice.value ||= pick(devices.value.ears, '', /headset|headphone|耳機/i);
    if (!microphone.value || !outputDevice.value) {
      message.value = '請接上實體麥克風和耳機，再重新試聽。';
      return;
    }
    if (needsSelection) {
      message.value = '請確認播放裝置，聽得到測試音後再按開始試聽。';
      return;
    }
    captionDirection.value = direction.value;
    await start();
  } finally { busy.value = false; }
}
</script>

<template>
  <section class="panel">
    <h1>想試聽哪個方向？</h1>
    <select v-model="direction" aria-label="試聽方向" :disabled="busy || active || directionsLoading">
      <option v-for="item in directions" :key="item.id" :value="item.id">{{ labels[item.id] || item.name }}</option>
    </select>
    <p>戴上耳機，允許麥克風後，等「請說話」再開口。</p>
    <p class="muted">語音會送至 Google 翻譯，並在本機以固定男聲播放。每次最多 3 分鐘。請勿在通話中試聽。</p>
    <div v-if="devices.mic.length && devices.ears.length">
      <label>麥克風<select v-model="microphone" :disabled="busy || active">
        <option v-for="d in devices.mic" :key="d.deviceId" :value="d.deviceId">{{ d.label }}</option>
      </select></label>
      <label>播放裝置<select v-model="outputDevice" :disabled="busy || active">
        <option v-for="d in devices.ears" :key="d.deviceId" :value="d.deviceId">{{ d.label }}</option>
      </select></label>
      <button v-if="!active && outputDevice" class="link" :disabled="busy" @click="testSound">播放耳機測試音</button>
      <p v-if="toneError" role="alert">{{ toneError }}</p>
    </div>
    <button v-if="active" class="stop" @click="stop">停止試聽</button>
    <button v-else-if="!direction && !directionsLoading" @click="loadDirections">重新連線</button>
    <button v-else :disabled="busy || !direction" @click="listen">{{ busy ? '請允許麥克風…' : devices.ears.length ? '開始試聽' : '允許麥克風並選擇耳機' }}</button>
    <p v-if="active" role="status">{{ status }}</p>
    <p v-if="message" role="alert">{{ message }}</p>
    <button v-if="!active && !busy" class="link" @click="emit('meet')">我想在 Meet 通話中使用 →</button>
  </section>
  <CallCaptions v-if="captionDirection === direction && (active || originalDisplay || translatedDisplay)"
                :key="direction" :preview="{ direction, originalDisplay, translatedDisplay, audioLevel, hint }" />
</template>
