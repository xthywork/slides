# 上傳區

把 HTML 簡報放進這個資料夾，推送到 GitHub 的 `main` 後，GitHub Actions 會在約 1–2 分鐘內自動：

1. 搬到 `presentations/<代號>/index.html`，內容不變，只加上隱藏的「‹ 簡報室」按鈕（滑鼠移到左上角才出現）。
2. 從 `<title>` 取標題、從 `<meta name="description">` 或第一段文字取簡介，登錄到 `presentations.json` 並產生封面。
3. 從這裡移除原檔，重新發布網站。

- 放在子資料夾，例如 `inbox/流程說明/xxx.html`，就會歸到「流程說明」類別；直接放在這裡則是「未分類」。
- 同檔名再放一次，會更新同一份簡報。
- 要下架時，刪除 `presentations/<代號>/` 資料夾即可，目錄會自動移除該項目。
- 簡報只能是單一 HTML 檔；圖片等外部檔案不會一起搬移。
- 上傳到公開 repository 的內容任何人都看得到，請先拿掉密碼、金鑰與個資。
