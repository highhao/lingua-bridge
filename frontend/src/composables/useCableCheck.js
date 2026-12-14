import { onUnmounted, ref, watch } from 'vue';
import { bindOutput, validateOutput } from '../domain/outputRouting.js';
import { cableCapture } from '../domain/deviceChoices.js';

// Listen only to the virtual microphone. Never feed this stream to Gemini.
export function useCableCheck(send, receive) {
  const checking = ref(false);
  const problem = ref('');
  let context, stream, timer;
  let generation = 0;

  function stopCheck() {
    generation++;
    clearTimeout(timer);
    checking.value = false;
    stream?.getTracks().forEach(track => track.stop());
    if (context && context.state !== 'closed') void context.close();
    context = stream = null;
    send.stop();
  }

  function fail() {
    problem.value = '無法回聽虛擬麥克風。請確認 CABLE Output 和耳機可用。';
    stopCheck();
  }

  async function check() {
    if (checking.value || send.state !== 'STOPPED') return;
    problem.value = send.message = '';
    const cable = cableCapture(send.microphones);
    const ears = receive.outputs.find(d => d.deviceId === receive.outputDevice);
    if (!cable || validateOutput('PREVIEW', ears)) return fail();
    checking.value = true;
    const current = ++generation;
    try {
      context = new AudioContext();
      await bindOutput(context, ears.deviceId);
      if (generation !== current) return;
      await context.resume();
      if (generation !== current) return;
      const acquired = await navigator.mediaDevices.getUserMedia({
        audio: { deviceId: { exact: cable.deviceId }, echoCancellation: false,
          noiseSuppression: false, autoGainControl: false }
      });
      if (generation !== current) {
        acquired.getTracks().forEach(track => track.stop());
        return;
      }
      stream = acquired;
      const track = stream.getAudioTracks()[0];
      if (track?.getSettings().deviceId !== cable.deviceId) return fail();
      track.onended = () => { if (current === generation) fail(); };
      context.createMediaStreamSource(stream).connect(context.destination);
      timer = setTimeout(stopCheck, 30000);
      await send.start({ translatedOnly: true });
    } catch {
      if (generation === current) fail();
    }
  }

  watch(() => send.state, state => {
    if (checking.value && state === 'STOPPED') stopCheck();
  });
  onUnmounted(() => { if (checking.value) stopCheck(); });
  return { checking, check, stopCheck, problem };
}
