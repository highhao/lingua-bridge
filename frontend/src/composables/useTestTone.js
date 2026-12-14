import { ref, watch, onUnmounted } from 'vue';
import { bindOutput } from '../domain/outputRouting.js';

export function useTestTone(output, scope) {
  const toneError = ref('');
  let sound;
  function closeSound() {
    if (sound && sound.state !== 'closed') void sound.close();
    sound = null;
  }
  watch([scope, output], () => { closeSound(); toneError.value = ''; });
  onUnmounted(closeSound);
  async function testSound() {
    closeSound();
    toneError.value = '';
    let ctx;
    try {
      ctx = sound = new AudioContext({ sampleRate: 16000 });
      await bindOutput(ctx, output());
      if (sound !== ctx) return;
      await ctx.resume();
      if (sound !== ctx) return;
      const oscillator = ctx.createOscillator();
      const volume = ctx.createGain();
      volume.gain.value = 0.05;
      oscillator.connect(volume).connect(ctx.destination);
      oscillator.onended = () => { if (sound === ctx) closeSound(); };
      oscillator.start();
      oscillator.stop(ctx.currentTime + 0.45);
    } catch {
      if (sound !== ctx && ctx) return;
      closeSound();
      toneError.value = '無法播放測試音，請檢查耳機連線，或改用新版 Chrome。';
    }
  }
  return { toneError, testSound };
}
