/** Queue 24 kHz mono PCM without accumulating stale audio indefinitely. */
export function createPcmPlayback(getContext, onOverload, onPending = () => {}) {
  let nextPlayback = 0;
  const playbackNodes = new Set();

  function clear() {
    for (const playing of playbackNodes) {
      playing.disconnect();
      try { playing.stop(); } catch { /* Already stopped. */ }
    }
    playbackNodes.clear();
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
    const samples = new Int16Array(data);
    const buffer = context.createBuffer(1, samples.length, 24000);
    const output = buffer.getChannelData(0);
    for (let index = 0; index < samples.length; index++) {
      output[index] = samples[index] / 32768;
    }
    const player = context.createBufferSource();
    player.buffer = buffer;
    player.connect(context.destination);
    playbackNodes.add(player);
    player.onended = () => {
      if (playbackNodes.delete(player) && !playbackNodes.size) onPending(false);
      player.disconnect();
    };
    nextPlayback = Math.max(nextPlayback, context.currentTime);
    player.start(nextPlayback);
    onPending(true);
    nextPlayback += buffer.duration;
  }

  return { play, clear };
}
