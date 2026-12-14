<script setup>
import { useSession } from '../composables/useSession.js';
import AudioInput from './AudioInput.vue';
import LiveStream from './LiveStream.vue';
import VoicePreview from './VoicePreview.vue';
const { language, languages, languagesLoading, refreshLanguages, session, message, busy, create, change, close, setAudio, translate, result } = useSession();
</script>
<template>
<a href="./">返回通話（重新載入）</a>
<details id="tools" open class="tools"><summary>其他測試工具</summary><section id="live" class="workspace">
      <div class="section-heading"><h2>連續字幕測試</h2><p>兩個方向各自開始與停止；目前需手動指定說話語言。</p></div>
      <div class="stream-grid"><LiveStream direction="INBOUND" /><LiveStream direction="OUTBOUND" /></div>
    </section>
    <VoicePreview />
    <details id="diagnostics" class="diagnostics">
      <summary>短音檔診斷工具</summary>
      <p class="disclosure">用於比較單次辨識結果，不代表連續會議模式。</p>
      <label for="target">翻譯方向</label>
      <select id="target" v-model="language" :disabled="languagesLoading || !languages.length">
        <option value="" disabled>{{ languagesLoading ? '讀取中…' : '請選擇語言' }}</option>
        <option v-for="item in languages" :key="item.id" :value="item.id" :disabled="!item.available">{{ item.sourceName }} → {{ item.name }}{{ item.available ? '' : '（目前不可用）' }}</option>
      </select>
      <button class="secondary" type="button" :disabled="languagesLoading || busy" @click="refreshLanguages(true)">重新整理語言</button>
      <button v-if="!session" :disabled="busy || languagesLoading || !language" @click="create">建立診斷會話</button>
      <template v-else>
        <p>目前設定：{{ languages.find(item => item.id === session.targetLanguage)?.name || session.targetLanguage }}</p>
        <button :disabled="busy" @click="change">套用到下一段</button><button class="secondary" :disabled="busy" @click="close">結束會話</button>
        <AudioInput :disabled="busy" @select="setAudio" />
        <button :disabled="busy || !languages.some(item => item.id === session.targetLanguage && item.available)" @click="translate">辨識並翻譯</button>
        <div v-if="result"><p>原文：{{ result.sourceText }}</p><p>譯文：{{ result.translatedText }}</p></div>
      </template>
      <p role="alert">{{ message }}</p>
    </details>
    </details>
</template>
