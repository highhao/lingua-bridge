import { ref } from 'vue';

/** One independent playback gate per direction. Capture for captions stays connected. */
export function createListening(playback) {
  const original = ref(false);
  const tabMuted = ref(false);
  let source;
  let destination;
  let enabled = false;

  function attach(input, context, isolated) {
    clear();
    enabled = true;
    tabMuted.value = isolated;
    // Without confirmed suppression only the browser may play the original.
    original.value = !isolated;
    if (!isolated) return;
    source = input;
    destination = context.destination;
  }

  function toggle() {
    if (!enabled || !source) return false;
    playback.clear();
    if (original.value) source.disconnect(destination);
    else source.connect(destination);
    original.value = !original.value;
    return true;
  }

  function clear() {
    enabled = false;
    if (source && original.value) source.disconnect(destination);
    source = destination = null;
    original.value = false;
    tabMuted.value = false;
    playback.clear();
  }

  function play(audio) {
    if (enabled && !original.value) playback.play(audio);
  }

  return { original, tabMuted, attach, toggle, clear, play };
}
