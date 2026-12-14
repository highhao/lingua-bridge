# API 與重現

開啟 [Swagger UI](http://127.0.0.1:8081/swagger-ui/index.html) 或 [OpenAPI JSON](http://127.0.0.1:8081/v3/api-docs)。[繁中 Postman 集合](../postman/voice-local.postman_collection.json) 在本機匯入，依序執行 0、1、1a、2b、2c、2d，預期 HTTP 403、200、403、200、400、404。不要同步帶 Token 的集合。Swagger Authorize 填本次啟動的 X-Local-Token，截圖先遮蔽。

## 三分鐘檢查本機後端

1. 啟動 start-backend.bat，開啟上方 Swagger UI。請用 127.0.0.1，以符合 Host 限制。
2. 未授權時執行 GET /api/v1/languages/gemini-directions，確認回 403。
3. 在另一個本機分頁開啟 [取得本機憑證](http://127.0.0.1:8081/api/v1/bootstrap)。此入口由 Filter 直接處理，Swagger 清單不會列出。只將 token 的值貼入 Authorize → localToken，不加 Bearer，不要使用 Gemini Key。
4. 重試方向查詢，應看到 200 和兩個方向。接著以 INVALID 建立會話，預期 400。完成後在 Authorize 登出並關閉憑證分頁。
5. 改用 Postman 時選 Import，匯入繁中集合。執行 1 會自動寫入 localToken。依上方六筆順序操作即可，不用手貼。結束後清空集合變數 localToken 和 sessionId，勿分享含憑證的回應。

## REST 請求與結果

| HTTP 操作 | 預期 |
|---|---|
| GET /api/v1/languages/gemini-directions 不帶 Token | 403 |
| GET /api/v1/bootstrap | 取得本機 token，勿分享 |
| 帶 X-Local-Token 重試方向查詢 | 200，data 列出 INBOUND、OUTBOUND。不能當作 Google 已連線 |
| POST /api/v1/sessions，JSON {"targetLanguage":"INVALID"} | 400，SYS_002 |
| 同上改 EN，需舊版模型 | 200，回傳 data.id；已定義但未設定的語言回 422 LANG_001 |
| POST /api/v1/sessions/{id}/translate | multipart audio，16 kHz 單聲道 16 位元 PCM WAV，至多 10 秒及 350000 bytes。成功含原文及譯文，空檔 400 |
| DELETE /api/v1/sessions/{id} | 結束診斷會話 |

診斷時先查 2 確認 EN 可用，再執行 3、3a、3b、3c、4、5。3a 預期重複會話 409。3b 為 PUT /api/v1/sessions/{id}/target-language，3c 為 POST /api/v1/sessions/{id}/utterances，確認段落的 sessionId。SSE 請在 3 與 5 之間另開請求 GET /api/v1/sessions/events，執行 3b 後確認 language 事件並取消訂閱。不要直接執行整個集合，4 需手選音檔。若中途停止，手動清除集合中的 Token 及會話 ID。

Gemini 由網頁連 /gemini-ws，第一則 JSON 含 token 與 direction。成功事件 LOADING → READY，接著雙向傳二進位音訊，ORIGINAL、TRANSLATED 回傳文字。STOP 結束。授權或方向不合法關閉 1008；方向占用回 ERROR / DIRECTION_BUSY 並關閉 1013；缺 Key 回 KEY_MISSING；達上限回 TIME_LIMIT。/hotkey-ws 使用相同來源及 Token 檢查，只送控制事件。Swagger 不描述這兩個 WS。

## 自動化測試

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
..\.venv-live\Scripts\python.exe -m unittest test_gemini_gateway test_gemini_live test_live_session test_hotkey_gateway
~~~

合成測試句可用「週五不行，週六八點半可以嗎？」。本機另有 sample-test.wav，未納入 Git。短音檔案例若缺少測資或舊模型，應分別註明跳過或失敗。
