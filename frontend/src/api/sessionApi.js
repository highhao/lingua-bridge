let localToken;
let geminiDirectionsPromise;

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
    throw new Error('無法讀取翻譯方向，請重新整理頁面。');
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
};
