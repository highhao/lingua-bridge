const cableDriver = /\bvb[- ]audio\s+virtual\s+cable\b/i;
const inputName = /\bcable\s+input\b/i;
const multiChannel = /\bcable\s+in\s+16\s*ch\b/i;

export function isVirtualCable(label = '') {
  return cableDriver.test(label) || inputName.test(label) || multiChannel.test(label) || /\bcable\s+output\b/i.test(label);
}

export function isCableInput(label = '') {
  if (multiChannel.test(label) || /\bcable\s+output\b/i.test(label)) return false;
  return inputName.test(label) || (cableDriver.test(label) && /^(喇叭|揚聲器|speakers?)\s*\(/i.test(label.trim()));
}

/** Validate explicit destinations before requesting audio capture. */
export function validateOutput(direction, device) {
  if (!['PREVIEW', 'OUTBOUND', 'INBOUND'].includes(direction)) return '無法確認播放方式。';
  if (!device) return '請先選擇譯音輸出裝置。';
  if (!device.label) return '尚無法確認裝置名稱，請先授權裝置後重新選擇。';
  const isCable = isVirtualCable(device.label);
  if (direction === 'PREVIEW' && (isCable || !device.deviceId || ['default', 'communications'].includes(device.deviceId))) {
    return '試聽請選擇實體耳機或喇叭。';
  }
  if (direction === 'OUTBOUND' && !isCableInput(device.label)) {
    return '送出端請選擇 VB-CABLE 的 CABLE Input，避免把譯音送到錯誤裝置。';
  }
  if (direction === 'INBOUND' && isCable) {
    return '接收端請選擇耳機，避免譯音送進虛擬麥克風。';
  }
  return '';
}

export async function bindOutput(context, deviceId) {
  if (!deviceId || typeof context.setSinkId !== 'function') {
    throw new Error('無法指定播放裝置，請使用支援音訊輸出選擇的瀏覽器。');
  }
  await context.setSinkId(deviceId);
  if (context.sinkId !== deviceId) {
    throw new Error('實際播放裝置與選擇不符，已停止。請重新選擇裝置。');
  }
}
