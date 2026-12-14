<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';

const voices = ref([]);
const selected = ref('');
const language = ref('en');
const status = ref('');
const playing = ref(false);
const available = computed(() => voices.value.filter(voice => voice.localService && voice.lang.toLowerCase().startsWith(language.value === 'zh' ? 'zh' : 'en')));
function refresh() {
  voices.value = window.speechSynthesis?.getVoices() || [];
  if (!available.value.some(voice => voice.voiceURI === selected.value)) selected.value = '';
}
function play() {
  const voice = available.value.find(item => item.voiceURI === selected.value);
  if (!voice || playing.value) return;
  const utterance = new SpeechSynthesisUtterance(language.value === 'zh' ? '你好，很高興認識你。' : 'Hello, nice to meet you.');
  utterance.voice = voice;
  utterance.lang = voice.lang;
  utterance.onend = () => { playing.value = false; status.value = '播放完成，請確認是否聽見。'; };
  utterance.onerror = () => { playing.value = false; status.value = '播放失敗，請檢查瀏覽器語音及系統輸出裝置。'; };
  playing.value = true;
  status.value = '播放中';
  window.speechSynthesis.speak(utterance);
}
function changeLanguage() { selected.value = ''; refresh(); }
onMounted(() => { if (window.speechSynthesis) { refresh(); window.speechSynthesis.addEventListener('voiceschanged', refresh); } });
onUnmounted(() => { if (window.speechSynthesis) { window.speechSynthesis.removeEventListener('voiceschanged', refresh); if (playing.value) window.speechSynthesis.cancel(); } });
</script>

<template>
  <section class="preview">
    <h2>語音合成測試</h2>
    <p>播放固定範例，先確認瀏覽器提供的本機語音。聲音送到系統預設輸出，尚不能選擇 VB-CABLE。</p>
    <label>測試語言 <select v-model="language" @change="changeLanguage"><option value="en">英文</option><option value="zh">中文</option></select></label>
    <label>本機聲音 <select v-model="selected" :disabled="!available.length"><option value="" disabled>請選擇聲音</option><option v-for="voice in available" :key="voice.voiceURI" :value="voice.voiceURI">{{ voice.name }}（{{ voice.lang }}）</option></select></label>
    <p v-if="!available.length">瀏覽器尚未提供此語言的本機語音；請檢查作業系統與瀏覽器支援。</p>
    <button type="button" :disabled="!selected || playing" @click="play">播放固定範例</button>
    <p role="status">{{ status }}</p>
    <p class="notice">僅供裝置與聲音預覽；不會自動播放會話譯文，也不會將譯音送給通話對方。顯示本機語音依賴瀏覽器回報，仍需實際確認。</p>
  </section>
</template>
<style scoped>
.preview{background:#fff;border-radius:14px;padding:1.3rem;margin:1.5rem 0}.preview label{display:block;margin:.5rem 0}.preview select{max-width:100%;padding:.5rem}.notice{font-size:.85rem;color:#526c65}
</style>
