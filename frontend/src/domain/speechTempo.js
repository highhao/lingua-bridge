// Shorten queued 24 kHz speech by joining similar waveforms instead of shifting pitch.
const RATE = 1.15;
const SAMPLES_PER_MS = 24;
const RESERVE_MS = 60;
const WINDOW = 10 * SAMPLES_PER_MS;
const SEARCH = 4 * SAMPLES_PER_MS;
const BLOCK = 80 * SAMPLES_PER_MS;

function bestOverlap(samples, start, target, limit) {
  let best = 0;
  let score = 0.55;
  const end = Math.min(target + SEARCH, limit);
  for (let skip = target; skip <= end; skip += 2) {
    let dot = 0, energy = 0;
    for (let i = start; i < start + WINDOW; i += 3) {
      const a = samples[i], b = samples[i + skip];
      dot += a * b;
      energy += a * a + b * b;
    }
    // Prefer the requested duration when several matches are equally good.
    const similarity = (energy ? 2 * dot / energy : 1) - (skip - target) / SEARCH * 0.05;
    if (similarity > score) {
      best = skip;
      score = similarity;
    }
  }
  return best;
}

export function shortenQueuedSpeech(samples, queuedSeconds) {
  let budget = Math.floor((queuedSeconds * 1000 - RESERVE_MS) * SAMPLES_PER_MS);
  if (budget <= 0 || samples.length < 2 * WINDOW) return samples;
  const result = new Int16Array(samples.length);
  let written = 0;
  for (let offset = 0; offset < samples.length; offset += BLOCK) {
    const block = samples.subarray(offset, offset + BLOCK);
    const target = Math.floor(block.length * (1 - 1 / RATE));
    const start = Math.floor((block.length - WINDOW - target - SEARCH) / 2);
    const skip = block.length >= 2 * WINDOW && budget >= target
      ? bestOverlap(block, start, target, budget) : 0;
    if (!skip) {
      result.set(block, written);
    } else {
      result.set(block.subarray(0, start), written);
      for (let i = 0; i < WINDOW; i++) {
        const t = i / (WINDOW - 1);
        result[written + start + i] = (1 - t) * block[start + i] + t * block[start + skip + i];
      }
      result.set(block.subarray(start + WINDOW + skip), written + start + WINDOW);
      budget -= skip;
    }
    written += block.length - skip;
  }
  return result.subarray(0, written);
}
