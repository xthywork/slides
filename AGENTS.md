# 簡報室工作規則

- 優先使用繁體中文。這是既有簡報入口，請在現有專案持續增加內容，不要為每份簡報另建入口網站。
- 開發前確認 Git 狀態與 remote，建立工作分支；驗證後合併到本機 main。未經要求不強制推送或重寫歷史。
- 使用者要求推送或更新公開網站時，GitHub 操作用 gh，Git 推送使用 SSH。
- 每份簡報放在 `presentations/<永久 slug>/index.html`。既有 slug 不任意改名，不覆蓋其他作品。
- 延續圖像化、新手友善的說明：大型 SVG 插圖、箭頭、播放與分段講解；主圖只留短標籤，細節放到右側。內容需要原始服務介面時，保留可切換的展示方式，虛構資料需標明。
- 保持簡報本身為單一 HTML，使用原生 CSS／JavaScript；不引入前端框架或非必要依賴。保持清楚的原生文字尺寸，不以 transform 縮小整個嵌入介面。
- 新增或改動簡報內容時，同步更新同目錄的 `speaker-notes.md`，使用 `scripts/render_notes.py` 產生 notes.html。
- 使用者也可把 HTML 丟進 `inbox/`，由 GitHub Actions 執行 `scripts/import_inbox.py` 自動收錄（標記 `auto`）；開始工作前先 `git pull` 取得 Actions 的提交。
- 完成新簡報後使用 `scripts/register_presentation.py` 收錄，核對真實頁數、類別、封面、相對路徑與可直接開啟的頁碼 hash。
- 新簡報加入返回入口與講稿連結；位於兩層簡報資料夾時，入口使用 `../../`。所有網站內部連結必須相容 GitHub Pages 的 `/presentation-hub/` 前綴。
- 有切頁進度時，使用 `presentation-hub:progress:<id>` 記錄 `{slide,total,visitedAt}`，localStorage 不可用時仍能正常閱讀。
- 入口只列真實完成的簡報，不加假案例、假數字或假功能。需求整理表單只複製製作需求，不宣稱會自動生成簡報。
- 沿用 `python3 serve.py` 的區網服務，預設 0.0.0.0:49183。只改靜態內容不需重啟；調整伺服器程式後才重啟並確認 HTTP 可用。
- 公開提交前檢查實際檔案與內嵌資源，不包含密碼、金鑰、真實主機清單或私人資料。保留第三方授權。
- 驗證重點：目錄登錄、所有相對連結、講稿、手機版面、搜尋／篩選／收藏／接續閱讀，以及新互動功能。適量驗證即可，不重跑無關測試。

- 已隱藏的舊簡報封存在 `old/`（目錄資料在 `old/presentations.json`），不列入首頁。
- `ai-agent-guide`（現位於 `old/ai-agent-guide/`）沿用 Service Harbor 的標題工具區與 footer。保留 ←／→ 在總覽與各段圖解間連續切換，章末接下一章、章首可返回上一章末段；↑／↓ 與空白鍵切章。footer 顯示含總覽及圖解的連續頁碼／總頁數，總數由內容計算。圖解只採手動切換，不提供自動播放按鈕、計時器或 P 快捷鍵。
