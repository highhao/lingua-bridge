import { shortenQueuedSpeech } from './speechTempo.js';

/** Queue 24 kHz mono PCM without accumulating stale audio indefinitely. */
export function createPcmPlayback(getContext, onOverload, onPending = () => {}) {
  let nextPlayback = 0;
  const audibleNodes = new Set();
  const playbackNodes = new Set();

  function clear() {
    for (const playing of playbackNodes) {
      playing.disconnect();
      try { playing.stop(); } catch { /* Already stopped. */ }
    }
    playbackNodes.clear();
    audibleNodes.clear();
    onPending(false);
    nextPlayback = 0;
  }

  function play(data) {
    const context = getContext();
    if (!context || !data.byteLength || data.byteLength % 2) return;
    if (nextPlayback - context.currentTime > 3) {
      onOverload();
      return;
    }
    const samples = shortenQueuedSpeech(new Int16Array(data), nextPlayback - context.currentTime);
    const buffer = context.createBuffer(1, samples.length, 24000);
    let peak = 0;
    const output = buffer.getChannelData(0);
    for (let index = 0; index < samples.length; index++) {
      peak = Math.max(peak, Math.abs(samples[index]));
      output[index] = samples[index] / 32768;
    }
    const player = context.createBufferSource();
    player.buffer = buffer;
    player.connect(context.destination);
    playbackNodes.add(player);
    player.onended = () => {
      playbackNodes.delete(player);
      if (audibleNodes.delete(player) && !audibleNodes.size) onPending(false);
      player.disconnect();
    };
    nextPlayback = Math.max(nextPlayback, context.currentTime);
    player.start(nextPlayback);
    // Ignore near-silent PCM for the indicator only. Preserve timing and samples.
    if (peak > 32) {
      audibleNodes.add(player);
      onPending(true);
    }
    nextPlayback += buffer.duration;
  }

  return { play, clear };
}
