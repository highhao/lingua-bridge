<script setup>
import { computed } from 'vue';
import { useTestTone } from '../composables/useTestTone.js';
import { useCableCheck } from '../composables/useCableCheck.js';
import { useCall } from '../composables/useCall.js';
import CallCaptions from './CallCaptions.vue';

const { send, receive, sendOnly, step, busy, active, devices, granted, ready, live, error, scan, next, start, stop, toggle } = useCall();
const { checking, check, stopCheck, problem } = useCableCheck(send, receive);
const steps = ['麥克風', '耳機', '連接 Meet'];
const question = computed(() => [
  '你想用哪支麥克風說話？', '你想從哪裡聽中文譯音？', 'Meet 的麥克風設好了嗎？',
][step.value - 1]);
const { toneError, testSound } = useTestTone(() => receive.outputDevice, step);
</script>

<template>
  <section class="panel">
    <template v-if="checking">
      <h1>回聽 CABLE Output</h1>
      <p role="status">{{ send.state === 'RUNNING' ? '請說「我們明天早上九點見」。耳機應該只聽到英文。' : '正在連接虛擬麥克風…' }}</p>
      <p>若同時聽到中文，請檢查 Windows 麥克風監聽與其他混音程式。30 秒後自動停止。</p>
      <button class="stop" @click="stopCheck">結束回聽</button>
    </template>
    <template v-else-if="!active">
      <ol class="steps" aria-label="通話設定">
        <li v-for="(name, i) in steps" :key="name" :aria-current="step === i+1 ? 'step' : undefined" :class="{done: step > i+1}">
          <span>{{ step > i+1 ? '✓' : i+1 }}</span>{{ name }}
        </li>
      </ol>
      <h1>{{ question }}</h1>
      <template v-if="step === 1">
        <template v-if="!granted">
          <p>下一步會跳出瀏覽器提示，請選「允許」。</p>
          <p class="muted">這一步只偵測裝置，不會開始翻譯或傳送聲音。</p>
          <button :disabled="busy" @click="scan(true)">{{ busy ? '正在偵測…' : '允許並偵測麥克風' }}</button>
        </template>
        <template v-else>
          <p>請選你平常說話用的麥克風。這裡不用選 Meet 的虛擬裝置。</p>
          <select v-if="devices.mic.length" v-model="send.microphone" aria-label="我的麥克風">
            <option disabled value="">請選擇麥克風</option>
            <option v-for="d in devices.mic" :key="d.deviceId" :value="d.deviceId">{{ d.label }}</option>
          </select>
          <p v-else>請接上實體麥克風，再按「重新偵測」。</p>
          <button v-if="send.microphone" :disabled="busy" @click="next">下一步，選耳機 →</button>
        </template>
      </template>
      <template v-if="step === 2">
        <p>建議戴耳機，避免麥克風又收到翻譯的聲音。</p>
        <select v-if="devices.ears.length" v-model="receive.outputDevice" aria-label="我的耳機">
          <option disabled value="">請選擇耳機</option>
          <option v-for="d in devices.ears" :key="d.deviceId" :value="d.deviceId">{{ d.label }}</option>
        </select>
        <p v-else>找不到播放裝置。請接上耳機，再按「重新偵測」。</p>
        <template v-if="receive.outputDevice">
          <button class="secondary" @click="testSound">試聽提示音</button>
          <button :disabled="busy" @click="next">下一步，連接 Meet →</button>
        </template>
      </template>
      <template v-if="step === 3">
        <template v-if="!devices.cable.length">
          <p>瀏覽器還沒找到 VB-CABLE 的播放端。</p>
          <p>已安裝請先重新偵測，仍找不到時請重開機。尚未安裝請下載 <a href="https://vb-audio.com/Cable/" target="_blank" rel="noopener noreferrer">VB-CABLE</a>，依提示重新啟動後，回來按「重新偵測」。</p>
        </template>
        <template v-else>
          <select v-if="devices.cable.length > 1 || !send.outputDevice" v-model="send.outputDevice" aria-label="虛擬音訊線">
            <option disabled value="">請選虛擬音訊線</option>
            <option v-for="d in devices.cable" :key="d.deviceId" :value="d.deviceId">{{ d.label }}</option>
          </select>
          <p v-if="send.outputDevice" class="muted">已偵測到 {{ devices.cable.find(d => d.deviceId === send.outputDevice)?.label }}</p>
          <p>Meet 麥克風請選 <strong>CABLE Output</strong>，喇叭選耳機。啟動前說話，對方應聽不到你。</p>
          <p class="muted">Google 會翻譯語音並模擬說話者的聲線。請先取得雙方同意。回聽前請離開通話並戴耳機。</p>
          <template v-if="ready">
            <button class="link" :disabled="busy || !send.outputDevice" @click="check">通話前測試虛擬麥克風</button>
            <p v-if="problem" role="alert">{{ problem }}</p>
            <button :disabled="busy || !send.outputDevice" @click="start(true)">只送英文，不分享分頁</button>
            <button class="secondary" :disabled="busy || !send.outputDevice" @click="start()">雙向翻譯，選擇 Meet 分頁</button>
            <p class="muted">每次最多 3 分鐘。雙向模式請勾選分享分頁音訊，雙方語音都會持續轉錄。</p>
          </template>
          <button v-else :disabled="send.directionsLoading" @click="send.loadDirections(); receive.loadDirections()">重新連接翻譯服務</button>
        </template>
      </template>
      <div class="links">
        <button v-if="step > 1" class="link" @click="step--">← 上一步</button>
        <button v-if="granted" class="link" :disabled="busy" @click="scan()">重新偵測</button>
        <button v-if="step === 3" class="link" @click="step = 1">重選麥克風</button>
      </div>
    </template>
    <template v-else>
      <h1 role="status">{{ live ? (sendOnly ? '只送英文' : '雙向通話中') : receive.state === 'CONNECTING' ? '請分享 Meet 分頁音訊' : '正在連接，請稍候…' }}</h1>
      <div v-if="!sendOnly" class="route">
        <div>我聽到的聲音<br><strong aria-live="polite">{{ receive.state !== 'RUNNING' ? '準備中' : receive.listening.original ? '對方原聲' : '中文譯音' }}</strong></div>
        <button v-if="receive.listening.tabMuted" class="secondary" :disabled="receive.state !== 'RUNNING'" @click="receive.listening.toggle">
          {{ receive.listening.original ? '聽中文譯音' : '聽對方原聲' }}
        </button>
      </div>
      <p v-if="receive.state === 'RUNNING' && !receive.listening.tabMuted" class="muted">無法確認 Meet 原音已關閉，為避免混音，暫停中文譯音。仍可查看繁中字幕。</p>
      <div class="route">
        <div>送給對方的聲音<br><strong aria-live="polite">{{ send.state === 'ORIGINAL' ? '中文原聲' : send.state === 'RUNNING' ? '英文譯音' : '尚未送出' }}</strong></div>
        <button v-if="!sendOnly" class="secondary" :disabled="!live" @click="toggle">{{ send.state === 'ORIGINAL' ? '改送英文譯音' : '改送中文原聲' }}</button>
      </div>
      <p v-if="sendOnly" role="status">{{ send.pendingAudio ? '正在送往 VB-CABLE' : send.receivedAudio ? '已收到譯音，請向對方確認' : '等待英文譯音…' }}</p>
      <p class="muted">Meet 麥克風請只選 CABLE Output。若停止後仍聽到中文，請先在 Meet 靜音並檢查麥克風。</p>
      <button class="stop" @click="stop">停止翻譯</button>
      <p v-if="!sendOnly" class="muted">{{ send.hotkeyStatus === 'READY' ? 'Ctrl + Shift + F10 切換送出　·　Ctrl + Shift + F11 停止' : '快捷鍵尚未就緒，請使用上方按鈕。' }}</p>
    </template>
    <div v-if="(checking || (active && sendOnly)) && send.translatedDisplay" class="captions">
      <strong>英文譯文</strong><p>{{ send.translatedDisplay }}</p>
    </div>
    <p v-if="error || toneError" role="alert">{{ toneError || error }}</p>
  </section>
  <CallCaptions v-if="active && !sendOnly" :send="send" :receive="receive" />
</template>
