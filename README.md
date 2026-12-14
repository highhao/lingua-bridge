# Lingua Bridge

給讀得懂英文、語音聊天時卻常要切回打字的繁中使用者。第一版以 Windows 和 Google Meet 測試一對一中英通話。你決定送出中文原聲或英文譯音，朋友可照常用手機或電腦接聽，無須安裝工具。

[產品與客群](docs/01-產品.md) · [後端、Swagger、Postman 與資安測試](docs/02-後端.md) · [安裝與啟動](#安裝與啟動) · [Meet 通話](#meet-通話)

> **原型限制**　已在本機聽到譯音。先前 Meet 測試中，遠端仍曾聽到中文，原因待確認。每條語音串流最多 3 分鐘。工具會將語音送交 Google 翻譯，中英文譯音均使用固定男聲，請先取得雙方同意，勿用於機密通話。

## 安裝與啟動

從 GitHub 的 **Code → Download ZIP** 下載並解壓縮，或使用收到的專案壓縮檔。在有 `README.md` 和三個 `.bat` 的資料夾開啟 PowerShell。以下僅供本機執行，無須對外開放連接埠。

| 想做什麼 | 需要準備 |
|---|---|
| 驗證 REST API | Windows、JDK 17 或 21、Maven。只做第 1 步，免金鑰。 |
| 自己試聽譯音 | 再準備 Node.js 22、Python 3.13、桌面版 Chrome 或 Edge、麥克風、耳機、網路與有模型權限的 Gemini API Key。 |
| 讓朋友聽到英文 | 再安裝 VB-CABLE，並在 Meet 指定虛擬麥克風。 |

### 1. 啟動 Java 後端

~~~powershell
mvn -f backend/pom.xml package
~~~

建置成功後，雙擊 `start-backend.bat`，保留視窗。開啟 [Swagger UI](http://127.0.0.1:8081/swagger-ui/index.html) 確認服務已啟動。若只看後端，接著依 [六筆驗證請求](docs/02-後端.md#postman) 操作即可。

### 2. 安裝網頁與語音服務

~~~powershell
npm.cmd --prefix frontend ci
py -3.13 -m venv .venv-live
.\.venv-live\Scripts\python.exe -m pip install -r speech-worker/requirements-live.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
~~~

在 `.env` 的 `GEMINI_API_KEY=` 後填入自己的金鑰並儲存。請勿把金鑰放進前端、Postman、Git 或截圖。使用 [Gemini Live Translate](https://ai.google.dev/gemini-api/docs/live-translate) 可能產生費用。變更金鑰後須重新啟動語音服務。

### 3. 開啟網頁

1. 雙擊 `start-stream-worker.bat`，確認語音服務在 `127.0.0.1:8766` 啟動。
2. 雙擊 `start-frontend.bat`，開啟 [翻譯網頁](http://127.0.0.1:5173)。請使用這個網址，避免來源驗證失敗。
3. 保留三個視窗。下次使用依序啟動後端、語音服務和網頁即可。若重新啟動後端，請重新整理頁面。

若電腦已有相鄰的 `mvp/.venv`，啟動腳本會優先使用該環境。尚未在全新電腦完成安裝驗證。

## 本機試聽

不用開 Meet 或安裝驅動。戴耳機，選「本機試聽」→「說中文，聽英文」，允許麥克風並確認播放裝置。先按「播放耳機測試音」，聽得到再按「開始試聽」。

看到「請說話」時說「週六晚上八點半見」。核對英文有沒有保留日期和時間，聽完再按「停止試聽」。若只有字幕，先確認畫面是否收到譯音，再檢查耳機與分頁靜音狀態。

## Meet 通話

### 1. 安裝虛擬麥克風

只需在操作翻譯的電腦安裝一次。從 [VB-Audio 官網](https://vb-audio.com/Cable/) 下載標準版 VB-CABLE，完整解壓縮。Windows x64 以系統管理員身分執行 `VBCABLE_Setup_x64.exe`，選 **Install Driver**，儲存工作後重新啟動電腦。驅動未隨附，使用前請確認 [原廠授權](https://vb-audio.com/Services/licensing.htm)。

按 `Win + R`，輸入 `mmsys.cpl`。確認「播放」有 CABLE Input 或「喇叭 (VB-Audio Virtual Cable)」，「錄製」有 CABLE Output。不要選 CABLE In 16 Ch。重開機後重新啟動三個服務。

### 2. 設定通話裝置

選「搭配 Google Meet 通話」，依序選實體麥克風、耳機，再按「下一步，連接 Meet」。如果已記住上次裝置，會直接進入第三步。

加入 Meet 後先靜音，到 **設定 → 音訊** 確認下表。網頁無法替你修改 Meet 的麥克風。

| 位置 | 麥克風 | 播放裝置 |
|---|---|---|
| 翻譯網頁 | 實體麥克風 | 中文送耳機，英文送 CABLE Input |
| Google Meet | **CABLE Output** | 實體耳機 |

### 3. 開始雙向翻譯

1. 按「選擇 Meet 分頁並開始翻譯」。
2. 在瀏覽器分享視窗選 **Chrome 分頁 → Meet 所在分頁**，勾選 **分享分頁音訊**，再按「分享」。不要選整個螢幕、視窗或翻譯工具本身。
3. 等畫面顯示「雙向通話中」。預設送出英文譯音。若未分享音訊，請重新選取分頁並勾選音訊。

| 想做什麼 | 操作 |
|---|---|
| 切換我聽到的聲音 | 第一列選對方原聲或中文譯音。瀏覽器無法確認原音已關閉時，只保留原音和字幕。 |
| 切換對方聽到的聲音 | 第二列切換中文原聲與英文譯音，或在快捷鍵就緒後按 `Ctrl + Shift + F10`。Meet 麥克風保持 CABLE Output。 |
| 核對文字 | 切換「繁中字幕」與「原文」，不影響聲音。原聲模式仍會傳送語音供轉錄。 |

### 4. 核對結果與結束

- **正常測試**　確認網頁選了英文譯音，再解除 Meet 靜音。說「週五不行，改週六晚上八點半」，請朋友不看字幕復述時間並確認沒有中文混入。
- **對方仍聽到中文**　停止工具，雙方同意後只說「測試一二三」。若對方仍聽到，請先將 Meet 靜音，再查是否選到實體麥克風、其他裝置或系統監聽。若停止後無聲，請離開通話並戴上耳機，在設定第三步展開「對方聽不到譯音？」→「測試虛擬麥克風」。說一句中文，耳機應只聽到英文。回聽最多 30 秒。
- **結束**　先在 Meet 靜音，再按「停止翻譯」。雙向模式也可按 `Ctrl + Shift + F11`。停止工具不會替 Meet 靜音。最後在各服務視窗按 `Ctrl+C`。
