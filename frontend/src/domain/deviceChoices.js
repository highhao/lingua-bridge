import { isCableInput, isVirtualCable } from './outputRouting.js';

const fixed = d => d.label && !['default', 'communications', ''].includes(d.deviceId);
export function choices(inputs, outputs) {
  return {
    mic: inputs.filter(d => fixed(d) && !isVirtualCable(d.label) && !/stereo mix|立體聲混音/i.test(d.label)),
    ears: outputs.filter(d => fixed(d) && !isVirtualCable(d.label)),
    cable: outputs.filter(d => fixed(d) && isCableInput(d.label)),
  };
}

export function pick(list, saved, preferred) {
  if (saved) return list.some(d => d.deviceId === saved) ? saved : '';
  return (list.find(d => preferred.test(d.label)) || list[0])?.deviceId || '';
}

export function readSettings() {
  try { return JSON.parse(localStorage.getItem('bridge.devices')) || {}; }
  catch { return {}; }
}

export function remember(settings) {
  try { localStorage.setItem('bridge.devices', JSON.stringify(settings)); }
  catch { /* Private browsing may disable storage. */ }
}

export function cableCapture(inputs) {
  const candidates = inputs.filter(d => fixed(d) && isVirtualCable(d.label)
    && !/16\s*ch|cable\s+input/i.test(d.label));
  return candidates.length === 1 ? candidates[0] : null;
}
