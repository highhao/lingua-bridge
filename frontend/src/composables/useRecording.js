import { onUnmounted, ref } from 'vue';
import { encodePcmWav } from '../domain/audioPcm.js';

export function useRecording(onReady) {
  const recording = ref(false), preparing = ref(false), error = ref(''), playbackUrl = ref('');
  let stream, recorder, timer, disposed = false;
  function clearPlayback() {
    if (playbackUrl.value) URL.revokeObjectURL(playbackUrl.value);
    playbackUrl.value = '';
  }
  function stop() {
    clearTimeout(timer);
    if (recorder && recorder.state !== 'inactive') { preparing.value = true; recorder.stop(); }
    stream?.getTracks().forEach(track => track.stop());
    recording.value = false;
  }
  async function start() {
    if (recording.value || preparing.value) return;
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      error.value = '瀏覽器不支援錄音，請使用新版 Chrome 或 Edge。'; return;
    }
    error.value = ''; clearPlayback(); onReady(null); preparing.value = true;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (disposed) { stream.getTracks().forEach(track => track.stop()); return; }
      const currentStream = stream, chunks = [];
      let total = 0, failed = false;
      recorder = new MediaRecorder(currentStream);
      const currentRecorder = recorder;
      recorder.ondataavailable = event => {
        total += event.data.size;
        if (total > 2_000_000) { failed = true; error.value = '錄音資料超過上限，請重新錄製。'; stop(); return; }
        if (event.data.size) chunks.push(event.data);
      };
      recorder.onerror = () => { failed = true; error.value = '錄音中斷，請檢查麥克風。'; stop(); };
      recorder.onstop = async () => {
        currentStream.getTracks().forEach(track => track.stop());
        if (disposed || failed) { preparing.value = false; return; }
        let audioContext;
        try {
          audioContext = new AudioContext();
          const decoded = await audioContext.decodeAudioData(await new Blob(chunks, { type: currentRecorder.mimeType }).arrayBuffer());
          const frames = Math.min(160000, Math.ceil(decoded.duration * 16000));
          if (frames <= 0) throw new Error('empty audio');
          const offline = new OfflineAudioContext(1, frames, 16000);
          const source = offline.createBufferSource();
          source.buffer = decoded; source.connect(offline.destination); source.start();
          const converted = await offline.startRendering();
          const wav = new Blob([encodePcmWav(converted.getChannelData(0))], { type: 'audio/wav' });
          if (!disposed) { playbackUrl.value = URL.createObjectURL(wav); onReady(new File([wav], 'recording.wav', { type: 'audio/wav' })); }
        } catch { if (!disposed) error.value = '無法處理錄音，請重新錄製或上傳 WAV 檔案。'; }
        finally { if (audioContext) await audioContext.close(); preparing.value = false; }
      };
      recorder.start(1000); recording.value = true;
      timer = setTimeout(stop, 10000);
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      error.value = '無法使用麥克風，請檢查瀏覽器權限與裝置。';
    } finally { preparing.value = false; }
  }
  onUnmounted(() => { disposed = true; stop(); clearPlayback(); });
  return { recording, preparing, error, playbackUrl, start, stop, clearPlayback };
}
