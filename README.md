# Lingua Bridge ｜ Windows 一對一語音翻譯原型

**你說中文，讓海外朋友聽到英文。朋友說英文，你在耳機裡聽中文，也能看原文與譯文。**

Lingua Bridge 是給能讀英文、卻常在語音聊天時切回打字的繁中使用者設計的 Windows 一對一原型。第一個情境是和海外朋友約下一場遊戲，測試兩人能不能少切換畫面，仍然約對星期和時間。

[產品提案與競品比較](docs/01-產品提案.md) · [Meet 操作與驗收](docs/06-通話驗收.md) · [第三方來源與授權](docs/08-第三方來源.md)

## 從哪裡看產品與後端

- [產品提案](docs/01-產品提案.md) 說明為何先解決一對一約時間、替代方式、首月計畫與兩週驗證門檻。價格和人數都是假設。
- [API 操作](docs/03-API.md) 可用 Swagger 或繁中 Postman 驗證正常及失敗請求，無需 Gemini Key。[實測紀錄](docs/04-驗證.md) 區分真正的本機呼叫和模擬音訊。
- [通話驗收](docs/06-通話驗收.md) 列出尚未通過的遠端測試。開發者已在本機聽到譯音，但先前 Meet 測試中對方仍聽到中文，原因待確認。

## 先選你要做的事

第一次下載請先看 [啟動與建置](#啟動)。已有環境可直接選教學。

| 我想… | 操作教學 |
|---|---|
| 自己聽一句翻譯，不開 Meet | [本機試聽，免裝驅動](docs/09-本機試聽.md) |
| 安裝或確認 Windows 虛擬音訊線 | [VB-CABLE 安裝，含重開機後檢查](docs/10-VB-CABLE安裝.md) |
| 讓 Meet 朋友聽到英文，自己聽中文 | [Meet 通話設定、快捷鍵與排錯](docs/11-Meet通話.md) |

**Meet 快捷鍵**　先在 Meet 手動把麥克風選為 CABLE Output，工具選實體麥克風。雙向模式下按 Ctrl + Shift + F10 切換中文原聲與英文譯音，免切換裝置。Ctrl + Shift + F11 停止工具，不會將 Meet 靜音。「只送英文」模式不啟用快捷鍵。

兩種翻譯都需要網路及 Gemini Key。只有 Meet 模式需要在操作工具的電腦安裝 VB-CABLE，受邀的朋友不用安裝。

**狀態**　Gemini 串流、分向路由、原聲切換及停止已寫入程式。通話另一端送達、實體熱鍵、音色穩定性、回授與延遲待驗。單條 Gemini 串流上限 180 秒，切換原聲仍受此上限限制，請主動停止。限可信任的本機單人環境，勿對外開放。音訊會送 Google，測試前須雙方同意。

## 啟動

在本資料夾執行。需要 Windows、JDK 17 或 21、Maven、Node.js 22、Python 3.13、支援 AudioContext.setSinkId 的桌面瀏覽器、耳機。僅 Meet 通話需要另裝 [VB-CABLE](https://vb-audio.com/Cable/)。Gemini 需要有模型使用權限的 Key，可能產生費用。

已建置的開發機可直接重啟 start-backend.bat、start-stream-worker.bat、start-frontend.bat，開啟 http://127.0.0.1:5173 。後端重啟後重新整理網頁。只在本機記住裝置 ID，重新整理後若裝置仍可用，選擇 Meet 時會直接進入第三步。開發工具獨立入口為 http://127.0.0.1:5173/#tools ，請在新頁面開啟。停止服務可在各自視窗按 Ctrl+C。

首次建置 PowerShell 指令如下。已有相鄰 mvp 虛擬環境時批次檔優先沿用。乾淨機器可建置 .venv-live，尚未在新機重裝驗證。

~~~powershell
mvn -f backend/pom.xml package
npm.cmd --prefix frontend ci
py -3.13 -m venv .venv-live
.\.venv-live\Scripts\python.exe -m pip install -r speech-worker/requirements-live.txt
~~~

依 .env.example 在本機 .env 設定 GEMINI_API_KEY，保留既有設定。不得把真實金鑰放進 Vue、Postman、截圖、壓縮檔或 Git。沒有 Key 時可跑 API、路由與模擬測試，不會得到真實譯音。

## 驗收索引

- [02 架構、資料與取捨](docs/02-架構.md)
- [03 API、Swagger、繁中 Postman 與測試指令](docs/03-API.md)
- [04 防護、實測及限制](docs/04-驗證.md)
- [05 AI 協作與本人決策](docs/05-AI協作.md)
- [06 通話驗收、展示腳本與市場紀錄](docs/06-通話驗收.md)

- [07 五題產品口述稿](docs/07-產品口述稿.md)

- [08 第三方軟體與參考來源](docs/08-第三方來源.md)

以編號文件為現行規格。其他文件為早期試驗記錄。舊版短 WAV／離線辨識另需相鄰 mvp 的模型、語言包與本機測試音檔，不隨 Git 散布。Gemini 主流程不依賴這些模型。
