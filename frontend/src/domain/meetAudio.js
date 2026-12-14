export function requestMeetTab() {
  return navigator.mediaDevices.getDisplayMedia({
    video: { displaySurface: 'browser' },
    audio: { suppressLocalAudioPlayback: true },
    selfBrowserSurface: 'exclude',
    surfaceSwitching: 'exclude',
    systemAudio: 'exclude',
  });
}

export async function suppressTabAudio(track) {
  const confirmed = () => track.getSettings?.().suppressLocalAudioPlayback === true;
  if (!confirmed() && navigator.mediaDevices.getSupportedConstraints?.().suppressLocalAudioPlayback) {
    try { await track.applyConstraints({ suppressLocalAudioPlayback: true }); }
    catch { return false; }
  }
  return confirmed();
}
