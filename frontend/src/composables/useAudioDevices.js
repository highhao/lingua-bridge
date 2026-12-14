import { ref } from 'vue';

export function useAudioDevices(state, message, stop) {
  const microphones = ref([]);
  const microphone = ref('');
  const outputs = ref([]);
  const outputDevice = ref('');

  async function refreshMicrophones() {
    try {
      const devices = await navigator.mediaDevices.enumerateDevices();
      microphones.value = devices.filter(device => device.kind === 'audioinput' && device.deviceId);
      outputs.value = devices.filter(device => device.kind === 'audiooutput' && device.deviceId && device.deviceId !== 'default');
      if (microphone.value && !microphones.value.some(device => device.deviceId === microphone.value)) microphone.value = '';
      if (outputDevice.value && !outputs.value.some(device => device.deviceId === outputDevice.value)) {
        if (state.value !== 'STOPPED') {
          message.value = '輸出裝置已中斷，翻譯已停止。';
          stop();
        }
        outputDevice.value = '';
      }
    } catch { message.value = '無法讀取麥克風清單，請檢查瀏覽器權限。'; }
  }

  async function selectOutput() {
    if (!navigator.mediaDevices?.selectAudioOutput) {
      message.value = '此瀏覽器不支援輸出裝置授權視窗。請先允許麥克風，再從清單選擇裝置。';
      return;
    }
    try {
      const selected = await navigator.mediaDevices.selectAudioOutput();
      await refreshMicrophones();
      if (!outputs.value.some(item => item.deviceId === selected.deviceId)) outputs.value.push(selected);
      outputDevice.value = selected.deviceId;
    } catch {
      message.value = '未選擇輸出裝置或瀏覽器拒絕授權。';
    }
  }

  async function authorizeDevices() {
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      await refreshMicrophones();
    } catch {
      message.value = '無法取得麥克風權限，請檢查瀏覽器設定。';
    } finally {
      stream?.getTracks().forEach(track => track.stop());
    }
  }

  return { microphones, microphone, outputs, outputDevice, selectOutput, authorizeDevices, refreshMicrophones };
}
