# Lingua Bridge｜中英雙向語音翻譯

通話時可分別切換自己和對方聽到的原聲或譯音，並隨時查看原文或繁中字幕。只需一方設定，對方無須額外安裝。

目標是支援多種通訊平台。目前 MVP 僅在 Windows 上使用 Google Meet 瀏覽器分頁測試一對一通話。

[產品介紹](docs/01-產品.md) ｜ [技術文件](docs/02-後端.md)

## 事前準備

| 想做什麼 | 需要準備 |
|---|---|
| 只測後端 | Windows、JDK 17 或 21、Maven。免金鑰。 |
| 本機試聽 | 再準備 Node.js 22、Python 3.13、Chrome 或 Edge、麥克風、耳機及 [Gemini Live API 金鑰](https://ai.google.dev/gemini-api/docs/live-translate)。 |
| Meet 通話 | 下載 [VB-CABLE](https://vb-audio.com/Cable/) 並解壓縮。Windows x64 以系統管理員執行 `VBCABLE_Setup_x64.exe`，選 Install Driver 後重開機。 |

## 安裝與啟動

在專案根目錄（含 `start-backend.bat`）開啟 PowerShell。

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

通話中，Meet 麥克風保持 **CABLE Output**，不用隨模式切換。

| 想做什麼 | 操作 |
|---|---|
| 改變對方聽到的聲音 | 按 `Ctrl + Shift + F10` 切換原聲與英文譯音。 |
| 改變自己聽到的聲音 | 在「我聽到的聲音」切換原聲與中文譯音。 |
| 核對文字 | 切換「原文」與「繁中字幕」，不影響聲音。 |
| 結束 | 先在 Meet 靜音，再按 `Ctrl + Shift + F11` 停止翻譯。關閉服務時在各視窗按 `Ctrl + C`。 |

<details>
<summary>常見問題：找不到裝置、聽到原聲、字幕重複或沒有回應</summary>

- **找不到 VB-CABLE**　按 `Win + R` 輸入 `mmsys.cpl`，確認「播放」有 CABLE Input 或 VB-Audio Virtual Cable 喇叭，「錄製」有 CABLE Output。不要選 CABLE In 16 Ch。
- **對方聽到中文**　先在 Meet 靜音，確認麥克風選 CABLE Output。若選實體麥克風，原聲會直接傳給對方。可離開通話，在設定第三步測試虛擬麥克風。
- **自己只聽見原聲**　若瀏覽器無法確認分頁原音已關閉，工具會保留原音與字幕，避免重疊播放。
- **兩欄字幕重複**　兩人戴耳機、分處不同空間重測。字幕依音源分欄，無法辨認個別發言者。
- **沒有字幕**　確認分享的是 Meet 分頁且已勾選音訊，再檢查麥克風與靜音。若出現錯誤碼，請看[串流錯誤](docs/02-後端.md#串流錯誤)。
- **服務重啟**　Java 重啟後重新整理網頁。更新金鑰後重啟 Python。若要恢復一般通話，先在 Meet 靜音並停止翻譯，再換回實體麥克風。

</details>
