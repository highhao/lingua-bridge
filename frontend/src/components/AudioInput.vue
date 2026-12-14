<script setup>
import { useRecording } from '../composables/useRecording.js';
defineProps({ disabled: Boolean });
const emit = defineEmits(['select']);
const { recording, preparing, error, playbackUrl, start, stop, clearPlayback } = useRecording(file => emit('select', file));
function selectFile(event) { clearPlayback(); emit('select', event.target.files?.[0] || null); }
</script>
<template>
  <div class="audio-input">
    <h3>選擇語音來源</h3>
    <p>直接錄音，或上傳已準備的音檔。錄音最多 10 秒，停止後可先回放再送出。</p>
    <button v-if="!recording" type="button" :disabled="disabled || preparing" @click="start">{{ preparing ? '處理錄音中…' : '開始錄音' }}</button>
    <button v-else type="button" @click="stop">停止錄音</button>
    <p v-if="recording" role="status">錄音中，最多 10 秒會自動停止。</p>
    <audio v-if="playbackUrl" :src="playbackUrl" controls aria-label="回放錄音" />
    <p v-if="error" role="alert">{{ error }}</p>
    <label for="audio">或選擇音檔</label>
    <input id="audio" type="file" accept="audio/wav,.wav" :disabled="disabled || recording || preparing" @change="selectFile">
    <p class="disclosure">上傳限 16 kHz、單聲道、16-bit PCM WAV，最多 10 秒；錄音會在瀏覽器轉成此格式。按翻譯後才會送到本機服務。</p>
  </div>
</template>
<style scoped>
.audio-input { margin-top: 1.3rem; border-top: 1px solid #c8dcd7; padding-top: .5rem; }
audio { display: block; max-width: 100%; margin: .8rem 0; }
input { max-width: 100%; }
</style>
