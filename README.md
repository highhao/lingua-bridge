# Lingua Bridge

讓使用者用母語和海外朋友通話，並由自己決定送出原聲或譯音。第一版在 Windows 上用 Google Meet 驗證兩人能否約好下一場遊戲。你說中文，工具把英文譯音送進通話軟體。朋友照常接聽，不必安裝工具。雙向模式還能把朋友的英文轉成中文語音和字幕。

雙向譯音已改用即時聲線匹配，嘗試保留每位說話者的語氣和節奏。聽感與長停頓後的穩定性待測。語音會送交 Google 處理，請先取得雙方同意。

> **目前進度**　開發者已在耳機聽到本機譯音。先前 Meet 測試中，對方仍聽到中文。遠端只收到英文、實體快捷鍵和長時間延遲都還需要驗收。

## 先選一條路徑

| 想確認什麼 | 從哪裡開始 | 需要準備 |
|---|---|---|
| 產品解決誰的問題 | [產品提案](docs/01-產品/01-產品提案.md) | 可直接閱讀 |
| 後端如何拒絕錯誤請求 | [API 與測試](docs/03-後端/02-API與測試.md) | 只需啟動 Java，免 Gemini Key |
| 自己聽中英文譯音 | [本機試聽](docs/02-操作/01-本機試聽.md) | 三個服務、Gemini Key、麥克風和耳機 |
| 對方能否只聽到英文 | [VB-CABLE 安裝](docs/02-操作/02-VB-CABLE安裝.md) → [Meet 通話](docs/02-操作/03-Meet通話.md) | 另需 VB-CABLE、Meet 和一位同意測試的朋友 |

## 啟動

在 Windows 專案根目錄開啟 PowerShell。後端需要 JDK 17 或 21 及 Maven。網頁試聽另需 Node.js 22、Python 3.13 和支援指定音訊輸出的桌面瀏覽器。

### 1. 建置後端

~~~powershell
mvn -f backend/pom.xml package
~~~

執行 `start-backend.bat`，開啟 [Swagger UI](http://127.0.0.1:8081/swagger-ui/index.html)。只驗證 REST API 可停在這一步。舊版 WAV 整合測試缺少外部模型或測資時可能跳過。

### 2. 建置網頁與語音服務

~~~powershell
npm.cmd --prefix frontend ci
py -3.13 -m venv .venv-live
.\.venv-live\Scripts\python.exe -m pip install -r speech-worker/requirements-live.txt
~~~

參考 `.env.example`，在根目錄的 `.env` 設定 `GEMINI_API_KEY`。不要覆寫已有的設定或提交金鑰。試聽與通話都會傳送音訊給 Google，可能產生費用。通話前須取得雙方同意。

### 3. 開啟試聽

保留後端視窗，依序執行 `start-stream-worker.bat`、`start-frontend.bat`，開啟 [Lingua Bridge](http://127.0.0.1:5173)。重新啟動後端後請重新整理頁面。結束時先將 Meet 靜音，停止工具，再到各視窗按 `Ctrl+C`。

僅限可信任的本機環境，請勿對外開放。開發機若已有相鄰的 `mvp/.venv`，批次檔會優先使用它。全新環境安裝仍待驗證。

## 文件索引

| 順序 | 主題 | 文件 |
|---|---|---|
| 01 | 產品 | [產品提案](docs/01-產品/01-產品提案.md) · [產品口述稿](docs/01-產品/02-產品口述稿.md) · [產品優化與驗證](docs/01-產品/03-產品優化與驗證.md) |
| 02 | 操作 | [本機試聽](docs/02-操作/01-本機試聽.md) · [VB-CABLE 安裝](docs/02-操作/02-VB-CABLE安裝.md) · [Meet 通話](docs/02-操作/03-Meet通話.md) |
| 03 | 後端 | [架構與資料流](docs/03-後端/01-架構與資料流.md) · [API 與測試](docs/03-後端/02-API與測試.md) · [資安與驗證紀錄](docs/03-後端/03-資安與驗證紀錄.md) · [第三方來源](docs/03-後端/04-第三方來源.md) |
| 04 | 驗收 | [通話驗收與展示](docs/04-驗收/01-通話驗收與展示.md) · [AI協作](docs/04-驗收/02-AI協作.md) |

舊版短音檔診斷可從 [開發工具](http://127.0.0.1:5173/#tools) 進入。離線模型、語言包及音檔未隨附，Gemini 主流程不依賴這些資源。
