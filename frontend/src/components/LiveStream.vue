<script setup>
import { useLocalStream } from '../composables/useLocalStream.js';

const props = defineProps({ direction: { type: String, required: true } });
const { source, language, state, message, rows, audioLevel, receivedAudio, olderRowsRemoved, start, stop } = useLocalStream(props.direction);
</script>
<template>
  <section class="live">
    <h3>{{ direction === 'INBOUND' ? '接收：對方語音' : '送出：我的麥克風' }}</h3>
    <p>本機連續字幕測試，每次最多 3 分鐘；來源語言需手動指定，不會自動分辨中英。</p>
    <label>來源 <select v-model="source" :disabled="state !== 'STOPPED'"><option value="tab">瀏覽器分頁音訊</option><option value="microphone">預設麥克風</option></select></label>
    <label>說話語言 <select v-model="language" :disabled="state !== 'STOPPED'"><option value="en">英文 → 繁中</option><option value="zh-TW">中文 → 英文</option></select></label>
    <button v-if="state === 'STOPPED'" type="button" @click="start">開始連續辨識</button>
    <button v-else type="button" @click="stop">停止</button>
    <p role="status">{{ { STOPPED: '已停止', CONNECTING: '連線中', LOADING: '模型準備中', RUNNING: '收音中', STOPPING: '處理最後一段' }[state] }}</p>
    <p v-if="state === 'CONNECTING' || state === 'LOADING'" class="notice">準備期間尚未開始辨識，請等「收音中」再讓對方說話。</p>
    <div v-if="state === 'RUNNING'" class="audio-monitor">
      <label>輸入音量 <meter min="0" max="100" :value="audioLevel">{{ audioLevel }}%</meter></label>
      <p>{{ receivedAudio ? '偵測到音訊；不代表已辨識出語音。' : '目前未偵測到明顯音量。請讓對方說話，或確認選到 Meet 分頁並分享音訊。' }}</p>
    </div>
    <p v-if="source === 'tab'" class="notice">在分享視窗選擇 Google Meet 所在分頁，並確認「分享分頁音訊」已開啟；不要選本工具的分頁。</p>
    <p v-if="message" role="alert">{{ message }}</p>
    <p v-if="olderRowsRemoved" class="notice">為限制記憶體，畫面只保留最近 50 段；較早字幕已從畫面移除。</p>
    <div class="transcripts" aria-live="polite"><article v-for="row in rows" :key="row.id"><small>{{ row.status }}</small><p class="transcript-text"><strong>原文</strong><span>{{ row.original }}</span></p><p v-if="row.translated" class="transcript-text"><strong>譯文</strong><span>{{ row.translated }}</span></p></article></div>
    <p class="notice">譯文可能誤解否定句。此測試尚無語音輸出、全域快捷鍵或自動語言判斷；開啟分頁分享前請取得通話參與者同意。</p>
  </section>
</template>
<style scoped>
.live{padding:1.2rem;border:1px solid #c8dcd7;border-radius:12px;margin:1rem 0}.live label{display:block}.audio-monitor meter{width:100%;height:1rem}.audio-monitor p{font-size:.85rem;color:#526c65}.transcripts{max-height:18rem;overflow:auto}.transcripts article{border-bottom:1px solid #c8dcd7;padding:.7rem 0}.transcripts p{margin:.3rem 0}.transcript-text{display:grid;grid-template-columns:3em minmax(0,1fr);gap:.4rem;white-space:pre-wrap;overflow-wrap:anywhere}.notice{font-size:.85rem;color:#5c696b}
</style>
