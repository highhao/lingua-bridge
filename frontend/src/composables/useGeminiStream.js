import { createListening } from '../domain/listening.js';
import { appendCaption, formatCaption } from '../domain/captions.js';
import { requestMeetTab, suppressTabAudio } from '../domain/meetAudio.js';
import { useAudioDevices } from './useAudioDevices.js';
import { useVoiceHotkeys } from './useVoiceHotkeys.js';
import { computed, onMounted, onUnmounted, ref } from 'vue';
import { sessionApi } from '../api/sessionApi.js';
import { createPcmPlayback } from '../domain/pcmPlayback.js';
import { bindOutput, validateOutput } from '../domain/outputRouting.js';

export function useGeminiStream(initialDirection = '', { preview = false } = {}) {

  const direction = ref('');
  const directions = ref([]);
  const directionsLoading = ref(true);
  const state = ref('STOPPED');
  const message = ref('');
  const original = ref('');
  const translated = ref('');
  const devices = useAudioDevices(state, message, stop);
  const { microphone, outputs, outputDevice, refreshMicrophones } = devices;
  const audioLevel = ref(0);
  const originalDisplay = computed(() => formatCaption(original.value));
  const translatedDisplay = computed(() => formatCaption(translated.value));
  let socket, media, context, source, node;
  let generation = 0;
  const audioArrived = ref(false);
  const receivedAudio = ref(false);
  const pendingAudio = ref(false);
  const playback = createPcmPlayback(() => context, () => {
    message.value = '語音輸出落後，已停止測試，避免播放過期譯音。';
    stop();
  }, pending => {
    pendingAudio.value = pending;
    if (pending) receivedAudio.value = true;
  });

  const listening = createListening(playback);

  function cleanup() {
    listening.clear();
    node?.disconnect();
    source?.disconnect();
    media?.getTracks().forEach(track => {
      track.onended = null;
      track.stop();
    });
    if (context && context.state !== 'closed') void context.close();
    media = context = source = node = null;
    audioLevel.value = 0;
  }

  async function loadDirections() {
    directionsLoading.value = true;
    try {
      directions.value = await sessionApi.geminiDirections();
      direction.value = initialDirection
        ? directions.value.find(item => item.id === initialDirection)?.id || ''
        : directions.value.find(item => item.id === 'OUTBOUND')?.id || directions.value[0]?.id || '';
      if (!direction.value) message.value = '目前沒有可用的測試方向。';
    } catch { message.value = '連不上翻譯服務，請先啟動本機服務，再重新整理。'; }
    finally { directionsLoading.value = false; }
  }

  function stop() {
    generation++;
    const current = socket;
    cleanup();
    if (current?.readyState === WebSocket.OPEN) {
      current.send('STOP');
      current.close();
    } else current?.close();
    socket = null;
    state.value = 'STOPPED';
  }

  function startOriginal() {
    if (preview || direction.value !== 'OUTBOUND' || state.value !== 'RUNNING') return;
    if (!listening.toggle()) return;
    state.value = 'ORIGINAL';
  }

  function startTranslation() {
    if (state.value !== 'ORIGINAL') return;
    if (!listening.toggle()) return;
    state.value = 'RUNNING';
  }

  const { hotkeyStatus, enableHotkeys, disableHotkeys } = useVoiceHotkeys(direction, state, startOriginal, startTranslation);

  async function start({ translatedOnly = false } = {}) {
    if (state.value !== 'STOPPED' || !direction.value) return;
    state.value = 'CONNECTING';
    message.value = '';
    audioArrived.value = false;
    receivedAudio.value = false;
    original.value = '';
    translated.value = '';
    const currentGeneration = ++generation;
    try {
      const output = outputs.value.find(device => device.deviceId === outputDevice.value);
      const outputError = validateOutput(preview ? 'PREVIEW' : direction.value, output);
      if (outputError) throw new Error(outputError);
      const captureTab = !preview && direction.value === 'INBOUND';
      if (!preview && !captureTab && !microphone.value) throw new Error('請重新選擇實體麥克風。');
      const acquired = captureTab
        ? await requestMeetTab()
        : await navigator.mediaDevices.getUserMedia({ audio: microphone.value ? { deviceId: { exact: microphone.value } } : true });
      if (generation !== currentGeneration) { acquired.getTracks().forEach(track => track.stop()); return; }
      media = acquired;
      if (!captureTab && /cable output/i.test(media.getAudioTracks()[0]?.label || '')) {
        throw new Error('請使用實體麥克風，避免重複收錄虛擬音訊。');
      }
      if (captureTab && media.getVideoTracks()[0]?.getSettings().displaySurface !== 'browser') {
        throw new Error('請選擇 Meet 瀏覽器分頁，不要分享整個螢幕或視窗。');
      }
      if (!media.getAudioTracks().length) throw new Error('沒有取得音訊，請確認已分享分頁音訊。');
      const capturedTabMuted = captureTab && await suppressTabAudio(media.getAudioTracks()[0]);
      if (!captureTab) await refreshMicrophones();
      if (generation !== currentGeneration) return;
      media.getTracks().forEach(track => { track.onended = () => { message.value = '音訊來源已停止。'; stop(); }; });
      context = new AudioContext({ sampleRate: 16000 });
      if (context.sampleRate !== 16000) throw new Error('瀏覽器不支援所需的 16 kHz 收音格式。');
      await bindOutput(context, outputDevice.value);
      if (generation !== currentGeneration) return;
      await context.audioWorklet.addModule('/pcm-worklet.js');
      if (generation !== currentGeneration) return;
      await context.resume();
      const token = await sessionApi.localToken();
      if (generation !== currentGeneration) return;
      socket = new WebSocket(`ws://${location.host}/gemini-ws`);
      socket.binaryType = 'arraybuffer';
      const currentSocket = socket;
      socket.onopen = () => {
        if (generation === currentGeneration) {
          currentSocket.send(JSON.stringify({ token, direction: direction.value }));
        }
      };
      socket.onmessage = event => {
        if (generation !== currentGeneration) return;
        if (event.data instanceof ArrayBuffer) {
          try {
            if (context?.state !== 'running') throw new Error();
            if (!event.data.byteLength || event.data.byteLength % 2) throw new Error();
            audioArrived.value = true;
            listening.play(event.data);
          } catch {
            message.value = '無法播放譯音，請確認輸出裝置後重新開始。';
            stop();
          }
          return;
        }
        const payload = JSON.parse(event.data);
        if (!source && payload.type === 'LOADING') state.value = 'LOADING';
        if (payload.type === 'ORIGINAL') original.value = appendCaption(original.value, payload);
        if (payload.type === 'TRANSLATED') translated.value = appendCaption(translated.value, payload);
        if (payload.type === 'ERROR' && payload.code === 'DIRECTION_BUSY') {
          message.value = '這個方向正在使用中，請先停止另一個分頁或稍後重試。';
          stop();
          return;
        }
        if (payload.type === 'ERROR') {
          message.value = payload.code === 'KEY_MISSING'
            ? '翻譯服務尚未設定完成，請查看啟動說明。'
            : '翻譯服務中斷，請確認網路後重新開始。';
          stop();
        }
        if (payload.type === 'TIME_LIMIT') {
          message.value = '本次 3 分鐘體驗已結束，可重新開始。';
          stop();
        }
        if (payload.type !== 'READY' || source || !context || !media) return;
        source = context.createMediaStreamSource(media);
        listening.attach(preview || translatedOnly ? null : source, context, !captureTab || capturedTabMuted);
        // Analysis-only node. No physical microphone output in translation mode.
        node = new AudioWorkletNode(context, 'pcm-worklet', { numberOfOutputs: 0 });
        node.port.onmessage = ({ data }) => {
          if (generation !== currentGeneration || socket?.readyState !== WebSocket.OPEN || !data.audio) return;
          audioLevel.value = Math.min(100, Math.round(data.level * 500));
          if (socket.bufferedAmount > 131072) {
            message.value = '音訊積壓，已停止測試。';
            stop();
            return;
          }
          socket.send(data.audio);
        };
        source.connect(node);
        state.value = 'RUNNING';
      };
      socket.onerror = () => {
        if (generation === currentGeneration) message.value = '無法連線本機串流服務。';
      };
      socket.onclose = event => {
        if (generation !== currentGeneration) return;
        if (state.value !== 'STOPPED' && event.code !== 1000 && !message.value) {
          message.value = '串流意外中斷。';
        }
        cleanup();
        socket = null;
        state.value = 'STOPPED';
      };
    } catch (error) {
      if (generation === currentGeneration) {
        const permission = preview ? '請允許麥克風權限後重試。' : '未取得授權。請允許麥克風，並選取 Meet 分頁分享音訊。';
        message.value = error.name === 'NotAllowedError' ? permission : error.message || '無法啟動收音。';
        stop();
      }
    }
  }
  onMounted(() => {
    void loadDirections();
    void refreshMicrophones();
    navigator.mediaDevices?.addEventListener('devicechange', refreshMicrophones);
    window.addEventListener('voice-emergency-stop', stop);
  });
  onUnmounted(() => {
    navigator.mediaDevices?.removeEventListener('devicechange', refreshMicrophones);
    window.removeEventListener('voice-emergency-stop', stop);
    disableHotkeys();
    stop();
  });

  return { direction, directions, directionsLoading, state, message, ...devices, listening, pendingAudio, audioArrived, receivedAudio, audioLevel, originalDisplay, translatedDisplay, hotkeyStatus, enableHotkeys, disableHotkeys, loadDirections, start, startOriginal, startTranslation, stop };
}
