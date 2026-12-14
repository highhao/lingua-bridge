let localToken;
let catalogPromise;
let geminiDirectionsPromise;

function responseError(result, status) {
  if (result.code === 'SESSION_002') return '已有本機會話。請切回原頁面結束會話；若原頁面已關閉，請重新啟動後端。';
  if (result.code === 'SPEECH_002') return '上一段翻譯仍在處理，請稍後再試。';
  if (result.code === 'LANG_001') return '所選語言目前不可用，請重新整理語言清單。';
  return `操作失敗（HTTP ${status}）`;
}

/** 本機憑證只存在頁面記憶體；跨網段正式身分機制尚未實作。 */
async function token() {
  if (!localToken) {
    const response = await fetch('/api/v1/bootstrap');
    if (!response.ok) throw new Error('無法連線本機後端');
    localToken = (await response.json()).token;
  }
  return localToken;
}

async function request(path, method, body) {
  const response = await fetch(path, {
    method,
    headers: { 'Content-Type': 'application/json', 'X-Local-Token': await token() },
    body: body ? JSON.stringify(body) : undefined,
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(responseError(result, response.status));
  }
  if (!result.success) throw new Error(result.error || '操作失敗');
  return result.data;
}

export const sessionApi = {
  localToken: token,
  geminiDirections(refresh = false) {
    if (!geminiDirectionsPromise || refresh) {
      geminiDirectionsPromise = request('/api/v1/languages/gemini-directions', 'GET').catch(error => {
        geminiDirectionsPromise = undefined;
        throw error;
      });
    }
    return geminiDirectionsPromise;
  },
  languages(refresh = false) {
    if (!catalogPromise || refresh) {
      catalogPromise = request('/api/v1/languages', 'GET').catch(error => {
        catalogPromise = undefined;
        throw error;
      });
    }
    return catalogPromise;
  },
  create: language => request('/api/v1/sessions', 'POST', { targetLanguage: language }),
  change: (id, language) => request(`/api/v1/sessions/${id}/target-language`, 'PUT', { targetLanguage: language }),
  close: id => request(`/api/v1/sessions/${id}`, 'DELETE'),
  async translate(id, audio) {
    const form = new FormData();
    form.append('audio', audio);
    const response = await fetch(`/api/v1/sessions/${id}/translate`, {
      method: 'POST', headers: { 'X-Local-Token': await token() }, body: form,
    });
    const result = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(responseError(result, response.status));
    if (!result.success) throw new Error('翻譯處理失敗');
    return result.data;
  },
  async events(signal) {
    const response = await fetch('/api/v1/sessions/events', {
      headers: { 'X-Local-Token': await token() }, signal,
    });
    if (!response.ok || !response.body) throw new Error('狀態連線失敗');
    return response.body;
  },
};
