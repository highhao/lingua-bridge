# VB-CABLE 安裝｜只需在操作翻譯的 Windows 電腦安裝一次

如果只想自己聽譯音，請直接使用 [本機試聽](01-本機試聽.md)。受邀的 Meet 朋友不必安裝。

Windows 有時會把 CABLE Input 顯示為 **喇叭 (VB-Audio Virtual Cable)**。工具會自動辨識它。請勿選 CABLE In 16 Ch，也不要把這個虛擬喇叭當成耳機。

## 先確認有沒有裝過

按 Win + R，輸入 `mmsys.cpl`，按 Enter。到「播放」找 **CABLE Input**，到「錄製」找 **CABLE Output**。若已依原廠指示重開機，兩個端點都有且已啟用，就可以跳到 [Meet 通話](03-Meet通話.md)。不必把它們設為 Windows 預設裝置。

## 第一次安裝（Windows x64）

1. 已下載 `VBCABLE_Driver_Pack46.zip` 可直接進下一步。還沒下載請到 [VB-Audio 官網](https://vb-audio.com/Cable/) 取得標準版 Windows 驅動。GitHub 專案不包含安裝程式。
2. 在 ZIP 上按右鍵 →「解壓縮全部」。已解壓縮就打開解壓後的資料夾。保留所有檔案，不要單獨移出 EXE。
3. 在 64 位元 Windows 找到 **VBCABLE_Setup_x64.exe**，按右鍵 →「以系統管理員身分執行」。確認來源後允許 Windows 權限提示。
4. 按 **Install Driver**。若看到的是 **Remove Driver**，先關閉視窗，回到上方檢查裝置，避免誤移除。
5. 安裝完成後儲存工作，重新啟動電腦。再用 `mmsys.cpl` 確認兩個端點都已出現並啟用。

## 重開機後

依序啟動專案根目錄的 `start-backend.bat`、`start-stream-worker.bat`、`start-frontend.bat`，保留三個視窗。第一次下載專案要先依 [README](../../README.md#啟動) 完成建置。

若 Windows 已看見端點但網頁找不到，重新開啟瀏覽器、允許麥克風後按「重新偵測」。若 Windows 也找不到，先確認驅動安裝及重新開機已完成。

VB-CABLE 是 VB-Audio 的 donationware，歡迎支持原作者。詳見 [第三方來源與授權](../03-後端/04-第三方來源.md)。

---

[回專案首頁](../../README.md) · [下一頁　Meet 通話](03-Meet通話.md)
