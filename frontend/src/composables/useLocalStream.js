import { onUnmounted, ref } from 'vue';
import { sessionApi } from '../api/sessionApi.js';
export function useLocalStream(direction) {
  const source = ref(direction === 'INBOUND' ? 'tab' : 'microphone');
  const language = ref(direction === 'INBOUND' ? 'en' : 'zh-TW');
  const state = ref('STOPPED'), message = ref(''), rows = ref([]);
  const audioLevel = ref(0), receivedAudio = ref(false), olderRowsRemoved = ref(false);
  let media, context, socket, node, gain, input, stopping = false, generation = 0, quietTimer;
  function cleanup() {
    clearTimeout(quietTimer);
    audioLevel.value = 0;
    node?.disconnect(); input?.disconnect(); gain?.disconnect();
    media?.getTracks().forEach(track => track.stop());
    if (context && context.state !== 'closed') void context.close();
    media = context = node = gain = input = null;
  }
  function stop() {
    if (stopping) return;
    stopping = true;
    generation++;
    if (socket?.readyState === WebSocket.OPEN) {
      state.value = 'STOPPING';
      const current = socket;
      let finished = false;
      const finish = () => {
        if (finished) return;
        finished = true;
        cleanup();
        if (current.readyState === WebSocket.OPEN) current.send('STOP');
      };
      if (node) {
        const previous = node.port.onmessage;
        node.port.onmessage = event => { if (event.data.flushed) finish(); else previous?.(event); };
        node.port.postMessage('FLUSH');
        setTimeout(() => { if (!finished) { message.value = '無法確認最後音訊是否完整送出。'; finish(); } }, 1000);
      } else finish();
      setTimeout(() => { if (current.readyState === WebSocket.OPEN) current.close(); }, 22000);
    } else { cleanup(); socket?.close(); state.value = 'STOPPED'; stopping = false; }
  }
  function eventReceived(payload) {
    if (payload.type === 'LOADING') { state.value = 'LOADING'; return; }
    if (payload.type === 'READY') return;
    if (payload.type === 'TIME_LIMIT') { message.value = '本次測試已達 3 分鐘上限，正在結束並處理最後內容。'; stopping = true; generation++; state.value = 'STOPPING'; cleanup(); return; }
    if (payload.type === 'STOP_TIMEOUT') { message.value = '停止時翻譯尚未完成，最後一段可能遺失。'; return; }
    if (!payload.utterance_id) return;
    let row = rows.value.find(item => item.id === payload.utterance_id);
    if (!row) { row = { id: payload.utterance_id, revision: 0, original: '', translated: '', status: '' }; rows.value.push(row); }
    if ((payload.type === 'PARTIAL' || payload.type === 'FINAL') && payload.revision >= row.revision) {
      row.revision = payload.revision; row.original = payload.text; row.status = payload.type === 'FINAL' ? '辨識完成' : '辨識中';
    } else if (payload.type === 'TRANSLATED' && payload.revision === row.revision) { row.translated = payload.text; row.status = '翻譯完成，請確認內容'; }
    else if (payload.type === 'SKIPPED') row.status = '系統忙碌，這段譯文已略過';
    else if (payload.type === 'FAILED') row.status = '翻譯失敗';
    else if (payload.type === 'LANGUAGE_UNCERTAIN') row.status = '文字與指定來源語言不符，或含中英混合；已保留原文、暫不翻譯。';
    if (rows.value.length > 50) { rows.value.splice(0, rows.value.length - 50); olderRowsRemoved.value = true; }
  }
  async function start() {
    if (state.value !== 'STOPPED') return;
    state.value = 'CONNECTING'; message.value = ''; rows.value = []; stopping = false;
    receivedAudio.value = false;
    olderRowsRemoved.value = false;
    const currentGeneration = ++generation;
    try {
      // Invoke capture directly from the click, before awaiting other operations.
      const acquired = source.value === 'tab'
        ? await navigator.mediaDevices.getDisplayMedia({ video: true, audio: true })
        : await navigator.mediaDevices.getUserMedia({ audio: true });
      if (currentGeneration !== generation) { acquired.getTracks().forEach(track => track.stop()); return; }
      media = acquired;
      if (!media.getAudioTracks().length) throw new Error('沒有收到音訊，請重新選擇分頁並勾選分享音訊。');
      media.getTracks().forEach(track => { track.onended = () => { message.value = '音訊分享或裝置已停止。'; stop(); }; });
      const token = await sessionApi.localToken();
      if (currentGeneration !== generation) return;
      socket = new WebSocket(`ws://${location.host}/stream-ws`);
      socket.onmessage = async event => {
        const payload = JSON.parse(event.data);
        eventReceived(payload);
        if (payload.type !== 'READY') return;
        try {
          context = new AudioContext({ sampleRate: 16000 });
          if (context.sampleRate !== 16000) throw new Error('unsupported sample rate');
          await context.audioWorklet.addModule('/pcm-worklet.js');
          if (currentGeneration !== generation || !media) { cleanup(); return; }
          input = context.createMediaStreamSource(media);
          node = new AudioWorkletNode(context, 'pcm-worklet');
          gain = context.createGain(); gain.gain.value = 0;
          node.port.onmessage = ({ data }) => {
            if (socket?.readyState !== WebSocket.OPEN) return;
            if (socket.bufferedAmount > 131072) { message.value = '處理跟不上收音，已停止以避免音訊無限累積。'; stop(); return; }
            audioLevel.value = Math.min(100, Math.round(data.level * 500));
            if (data.level > 0.002) {
              receivedAudio.value = true;
              clearTimeout(quietTimer);
              quietTimer = setTimeout(() => { receivedAudio.value = false; }, 2500);
            }
            socket.send(data.audio);
          };
          input.connect(node); node.connect(gain); gain.connect(context.destination);
          await context.resume();
          if (currentGeneration === generation) state.value = 'RUNNING';
        } catch { message.value = '無法啟動連續音訊處理，請確認瀏覽器與裝置。'; stop(); }
      };
      socket.onopen = () => socket.send(JSON.stringify({ token, direction: direction, language: language.value }));
      socket.onerror = () => { message.value = '無法連線串流服務；請確認 Java 與串流服務均已啟動。'; };
      socket.onclose = event => { if (!stopping && event.code !== 1000) message.value = `串流意外中斷（${event.code}），請檢查本機服務或重新啟動。`; cleanup(); socket = null; state.value = 'STOPPED'; stopping = false; };
    } catch (error) { message.value = error.message || '無法使用音訊來源。'; cleanup(); state.value = 'STOPPED'; }
  }
  onUnmounted(() => { cleanup(); socket?.close(); });

  return { source, language, state, message, rows, audioLevel, receivedAudio, olderRowsRemoved, start, stop };
}
