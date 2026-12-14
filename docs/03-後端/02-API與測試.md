# API 與測試

只測下列六筆 REST 請求時，依 [啟動](../../README.md#啟動) 建置並執行 Java 即可。選 Swagger 或 Postman 任一方式。

## Swagger

1. 開啟 [Swagger UI](http://127.0.0.1:8081/swagger-ui/index.html) 或查看 [OpenAPI JSON](http://127.0.0.1:8081/v3/api-docs)。請使用 `127.0.0.1` 以符合 Host 限制。
2. 未授權時，在方向查詢按 Try it out → Execute，預期 403。
3. 另開分頁 [取得本機憑證](http://127.0.0.1:8081/api/v1/bootstrap)。這個入口由 Filter 處理，Swagger 不列出。將 token 值貼入 Authorize → localToken，不加 Bearer，不要貼 Gemini Key。
4. 重試方向查詢，預期 200。依下表試送不合法語言，預期 400。完成後在 Authorize 登出並關閉憑證分頁。

## Postman

匯入 [繁中集合](../../postman/voice-local.postman_collection.json)，依表格順序執行。第 1 筆編號為 0，編號 1 自動寫入憑證。結束後清空集合變數 `localToken`、`sessionId`。不要同步或截圖含憑證的回應。

| 編號 | 操作 | 預期 HTTP 結果 |
|---|---|---|
| 0 | GET `/api/v1/languages/gemini-directions`，無 Token | 403 |
| 1 | GET `/api/v1/bootstrap` | 200，取得本機憑證 |
| 1a | 方向查詢，帶錯誤憑證 | 403 |
| 2b | 方向查詢，帶正確 `X-Local-Token` | 200，INBOUND、OUTBOUND |
| 2c | POST `/api/v1/sessions`，送出 `{"targetLanguage":"INVALID"}` | 400，SYS_002 |
| 2d | POST `/api/v1/sessions/{id}/utterances`，使用全零 UUID | 404，SESSION_001 |

## 即時語音與控制

方向查詢只讀取設定，無法確認 Gemini 是否可用。即時通話需另外啟動網頁和 Python。

網頁連線至 `/gemini-ws`，第一則 JSON 含 token 與 direction。成功事件 LOADING → READY，接著雙向傳二進位音訊，ORIGINAL、TRANSLATED 回傳文字。送出 `STOP` 結束。

| 情況 | 串流回應 |
|---|---|
| 授權或方向不合法 | 關閉碼 1008 |
| 同方向已有連線 | DIRECTION_BUSY，關閉碼 1013 |
| 缺少金鑰 | KEY_MISSING |
| 達時間上限 | TIME_LIMIT |

`/hotkey-ws` 只送控制事件，與語音連線使用相同來源及 Token 檢查。Swagger 僅列出 HTTP API。

## 選用的舊版 WAV 診斷

需開發機相鄰的 `mvp` 環境、離線模型、語言包與測試音檔。不要直接執行整個集合。

| 操作 | 預期 |
|---|---|
| POST /api/v1/sessions，目標 EN | 200 與 data.id，未配置語言回 422 LANG_001 |
| POST /api/v1/sessions/{id}/translate | multipart audio，16 kHz 單聲道 16 位元 PCM WAV，至多 10 秒及 350000 bytes。成功含原文及譯文，空檔 400 |
| DELETE /api/v1/sessions/{id} | 結束診斷會話 |

診斷時先查 2 確認 EN 可用，再執行 3、3a、3b、3c、4、5。3a 預期重複會話 409。3b 為 PUT /api/v1/sessions/{id}/target-language，3c 為 POST /api/v1/sessions/{id}/utterances，確認段落的 sessionId。SSE 請在 3 與 5 之間另開請求 GET /api/v1/sessions/events，執行 3b 後確認 language 事件並取消訂閱。不要直接執行整個集合，4 需手選音檔。若中途停止，手動清除集合中的 Token 及會話 ID。

## 自動化測試

從專案根目錄執行。最後一組 Python 全量測試僅適用已有相鄰 mvp 環境的開發機。

~~~powershell
mvn -f backend/pom.xml test
Push-Location frontend
node --test tests/*.test.mjs
npm.cmd run build
Pop-Location
Push-Location speech-worker
..\..\mvp\.venv\Scripts\python.exe -m unittest discover
Pop-Location
~~~

完整回歸使用開發機舊版模型環境。純 Gemini 安裝可在 speech-worker 執行下列子集，不需要真實 Key 或收音。測試使用記憶體資料及模擬供應商。

~~~powershell
..\.venv-live\Scripts\python.exe -m unittest test_gemini_gateway test_gemini_live test_gemini_session test_live_session test_live_captions test_hotkey_gateway
~~~

合成測試句可用「週五不行，週六八點半可以嗎？」。本機另有 sample-test.wav，未納入 Git。短音檔案例若缺少測資或舊模型，應分別註明跳過或失敗。

---

[回專案首頁](../../README.md) · [下一頁　資安與驗證紀錄](03-資安與驗證紀錄.md)
