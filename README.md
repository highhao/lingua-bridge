# Lingua Bridge｜中英雙向語音翻譯

和海外朋友通話，不用停下來打字翻譯。**你說中文，對方聽英文。對方說英文，你聽中文。** 只有你需要設定，對方照常加入 Google Meet。

[產品與客群](docs/01-產品.md) · [後端架構與測試](docs/02-後端.md) · [免金鑰串流測試](docs/02-後端.md#免金鑰跑一次通話) · [常見問題](docs/02-後端.md#常見問題)

## 事前準備

| 想做什麼 | 需要準備 |
|---|---|
| 只測後端 | Windows、JDK 17 或 21、Maven。免金鑰。 |
| 本機試聽 | 再準備 Node.js 22、Python 3.13、Chrome 或 Edge、麥克風、耳機及 [Gemini Live API 金鑰](https://ai.google.dev/gemini-api/docs/live-translate)。 |
| Meet 通話 | 再安裝 [VB-CABLE](https://vb-audio.com/Cable/)，完成後重開機。[安裝步驟](docs/02-後端.md#找不到虛擬麥克風) |

## 安裝與啟動

登入有存取權的 GitHub 帳號，**[下載專案 ZIP](https://github.com/highhao/lingua-bridge/archive/refs/heads/main.zip)** 並解壓縮。開啟含有 `start-backend.bat` 的資料夾，在檔案總管網址列輸入 `powershell`，按 Enter。

**只測後端**　執行下方第一行，再雙擊 `start-backend.bat`。[Swagger](http://127.0.0.1:8081/swagger-ui/index.html) · [Postman](docs/02-後端.md#postman)

**試聽或通話**　首次使用依序執行以下指令。

~~~powershell
mvn -f backend/pom.xml package
npm.cmd --prefix frontend ci
py -3.13 -m venv .venv-live
.\.venv-live\Scripts\python.exe -m pip install -r speech-worker/requirements-live.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
~~~

在 `.env` 的 `GEMINI_API_KEY=` 後填入金鑰並儲存。請勿上傳此檔。

**每次啟動**　依序雙擊 `start-backend.bat` → `start-stream-worker.bat` → `start-frontend.bat`，保留視窗，開啟 [翻譯網頁](http://127.0.0.1:5173)。

> 試聽與通話都會將語音送往 Google，可能產生費用。通話前請取得對方同意。每次最多 3 分鐘。

## 本機試聽

選「本機試聽」→ 選翻譯方向 → 允許麥克風、選耳機 → 按「開始試聽」。說「週六晚上八點半見」，核對譯音和字幕。

## Meet 通話

1. **翻譯網頁**　選「搭配 Google Meet 通話」，選實體麥克風和耳機。
2. **Meet**　先靜音。到「設定 → 音訊」，麥克風選 **CABLE Output**，喇叭選耳機。
3. **回到翻譯網頁**　按「選擇 Meet 分頁並開始翻譯」，選 Meet 分頁，開啟 **分享分頁音訊**。顯示「雙向通話中」後解除 Meet 靜音。

`Ctrl + Shift + F10` 切換送出的原聲／英文譯音。結束前先在 Meet 靜音，再按 `Ctrl + Shift + F11` 停止翻譯。
