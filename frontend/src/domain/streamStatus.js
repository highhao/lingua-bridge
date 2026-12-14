const messages = new Map([
  ['GEMINI_LIMIT', 'Gemini 用量或請求頻率達上限。請檢查配額，稍後再試。'],
  ['GEMINI_ACCESS', 'Gemini 拒絕授權。請檢查金鑰與模型權限，再重啟語音服務。'],
  ['GEMINI_MODEL', '找不到 Gemini 模型，請確認模型設定。'],
  ['GEMINI_UNAVAILABLE', 'Gemini 暫時無法提供服務，請稍後重試。'],
  ['STREAM_NETWORK', '語音連線中斷，請確認網路後重新開始。'],
  ['STREAM_TIMEOUT', '串流等待逾時，請檢查網路和收音裝置。'],
  ['KEY_MISSING', '翻譯服務尚未設定金鑰，請查看啟動說明。'],
  ['DIRECTION_BUSY', '這個方向正在使用中，請先停止另一個分頁。'],
  ['SESSION_ENDING', '翻譯服務即將結束連線，請重新開始。'],
  ['STREAM_FAILED', '串流處理失敗，請檢查音訊和服務後重試。'],
]);

export function streamError(code) {
  const safe = messages.has(code) ? code : 'STREAM_FAILED';
  return messages.get(safe) + '（' + safe + '）';
}

export function createAudioMonitor(start) {
  let lastFrame = start;
  let lastSignal = start;
  let awaitingText = null;
  return {
    frame(level, now) {
      lastFrame = now;
      if (level < 0.008) return;
      lastSignal = now;
      awaitingText ??= now;
    },
    caption() { awaitingText = null; },
    check(now) {
      if (now - lastFrame >= 4000) return '未收到音訊封包，請停止後重選音源。';
      if (awaitingText !== null && now - awaitingText >= 10000) return '收到聲音但尚無字幕，請確認人聲或重新開始。';
      if (now - lastSignal >= 8000) return '目前音量很低。若正在說話，請檢查音源與靜音設定。';
      return '';
    },
  };
}
