# 我的簡報室

集中瀏覽圖像動畫簡報、互動展示與摘要講稿的個人入口。使用原生 HTML／CSS／JavaScript，無須安裝前端套件或編譯框架。

- 公開入口：https://slides.xthy.work/
- 原始碼：https://github.com/xthywork/slides

## 日常使用

搜尋主題、依類別篩選，或把常用簡報加入收藏。簡報會記住這個瀏覽器上次的頁碼，回到入口可接續閱讀。收藏、閱讀進度與下一份簡報的需求草稿存放在自己的瀏覽器，不會上傳 GitHub。

「準備下一份簡報」會整理並複製製作需求，交由助理製作，不會直接呼叫 AI 或自動產生新內容。

目前收錄：

| 簡報 | 內容 | 頁數 |
| --- | --- | --- |
| [Service Harbor](presentations/service-harbor/) | 服務管理的圖像動畫、原版前端展示與摘要講稿 | 13 |
| [Fork Quest](presentations/fork-quest/) | Codex Fork、Git 分支、Worktree 與 GitHub 協作的互動課程 | 6 章 |
| [AI Agent 入門](presentations/ai-agent-guide/) | 適合報告的 20 章 AI 圖解，介紹記憶、RAG、研究查核與交接，附延伸練習及範本 | 20 章 |
| [為什麼大量資料會讓 RAG 找不到正確答案？](presentations/rag-to-wiki/) | 以訂單 API 逾時與 CHG-2841 案例，介紹 Top-K 限制、LLMWiki 知識整合及適用前提 | 12 |
| [Grok Bot：Agent 團隊架構](presentations/grok-bot-agent-architecture/) | 固定滿版流程圖，說明三層責任、主管分工、資料交接與成果驗收 | 12 |

Service Harbor 的主機、服務與日誌使用虛構資料；介面不會連接正式系統。

## 手機、平板與安裝成 App

首頁會依螢幕寬度與方向自動排版：桌機多欄、平板 3–4 欄、手機 2 欄，手機橫放時縮小頁首並多放幾欄；也會避開瀏海與圓角的安全區域。

公開網站（HTTPS）支援 PWA：手機瀏覽器選「加入主畫面」、桌面 Chrome／Edge 點網址列的安裝圖示，就能像 App 一樣開啟。`sw.js` 讓頁面與 `presentations.json` 先抓網路（新上傳的簡報立刻看得到），離線時改用快取；開過的簡報會存在裝置上，離線也能再開。區網的 `http://` 網址不支援 Service Worker，這部分只在 HTTPS 生效。

修改快取策略時把 `sw.js` 的 `VERSION` 加一。App 圖示由 `python3 scripts/make_icons.py` 產生在 `assets/icons/`。

## 本機啟動

需要 Python 3.9 以上，不需額外安裝套件：

```bash
python3 serve.py
```

預設綁定 `0.0.0.0:49183`。用 `http://<這台電腦的區網 IP>:49183/` 開啟入口。可用 `--host` 與 `--port` 改變監聽位置。

舊的 `/notes` 與 `/speaker-notes.md` 會轉向 Service Harbor 的新位置；舊入口的 `#slide-數字` 也會轉到對應簡報。帶有查詢參數的本機網址會轉到不帶參數的網址。

如需以使用者服務常駐：

```bash
python3 scripts/install_user_service.py
systemctl --user status presentation-hub.service
```

這會安裝目前 checkout 的服務並在失敗時重啟。若已用 `python3 serve.py` 手動啟動同一個 Port，請先停止該手動程序。使用者未登入時能否開機啟動，依主機的 linger 設定；此程式不改動登入設定。

## 最快的方式：丟進 inbox/ 自動收錄

把做好的單一 HTML 檔上傳到 repository 的 `inbox/`（GitHub 網頁的 Add file → Upload files 也可以），推送到 `main` 後，GitHub Actions（`.github/workflows/import-inbox.yml`）約 1–2 分鐘內會：

- 搬到 `presentations/<代號>/index.html`，內容不變，只加上隱藏的「‹ 簡報室」按鈕（滑鼠移到左上角才出現）。
- 以 `<title>` 為標題、`<meta name="description">` 或第一段文字為簡介，登錄到 `presentations.json` 並產生封面。
- 從 `inbox/` 移除原檔並重新發布網站。

放在 `inbox/<分類名稱>/` 會歸入該類別，直接放在 `inbox/` 為「未分類」。英文檔名直接當代號；含中文的檔名會產生固定的短代號。同檔名再上傳會更新同一份（已整理成正式收錄的簡報只換頁面內容，保留類別、頁數與講稿）；刪除 `presentations/<代號>/` 資料夾即可下架。自動收錄的項目在目錄中標記 `"auto": true`，不顯示頁數；手動登錄的簡報不會被覆蓋。

Actions 會推送新的提交，本機作業前請先 `git pull`。本機也可執行 `python3 scripts/import_inbox.py` 做同樣的事。

## 新增一份簡報

每份簡報有自己的資料夾與永久 slug，更新現有作品時保留原 slug。

```text
presentations/
  service-harbor/
    index.html
    notes.html
    speaker-notes.md
  new-topic/
    index.html
    speaker-notes.md
```

先完成 `presentations/new-topic/index.html`，有講稿時放入同目錄的 `speaker-notes.md`，再執行：

```bash
python3 scripts/register_presentation.py \
  --id new-topic \
  --title '新的簡報主題' \
  --subtitle '一個容易理解的副標題' \
  --description '介紹這份簡報能幫聽眾理解什麼。' \
  --category '主題介紹' \
  --slides 10 \
  --tags '圖像動畫' '新手入門'
```

捲動式課程可加上 `--unit 章`，並以章節數填入 `--slides`；省略時以頁數顯示。

此命令會新增或更新 `presentations.json`、在有 Markdown 講稿時產生 `notes.html`，並在封面不存在時建立 SVG 封面。已有精心設計的封面不會被覆蓋。入口會自動讀取清單中的新項目，無須修改首頁。

只更新講稿時：

```bash
python3 scripts/render_notes.py presentations/new-topic/speaker-notes.md
```

新簡報可在切頁時記錄進度，供入口「接續閱讀」使用：

```javascript
try {
  localStorage.setItem('presentation-hub:progress:new-topic', JSON.stringify({
    slide: currentPage,
    total: pageCount,
    visitedAt: Date.now()
  }));
} catch {}
```

頁碼從 `1` 開始。簡報的 `#slide-N` 必須能直接開啟對應頁；加入返回入口的連結時使用 `../../`，以相容區網與 GitHub Pages 的 repository 子路徑。

## 檔案與維護

- `index.html`：入口外觀、搜尋、篩選、收藏與需求草稿。
- `presentations.json`：簡報清單；只收錄實際完成的內容。
- `presentations/`：簡報與講稿，每份獨立保存。
- `assets/`：SVG 封面與公開資源。
- `serve.py`：本機 HTTP 服務與舊網址導向。
- `scripts/`：登錄簡報與產生靜態講稿的輔助程式。

GitHub Pages 從 `main` 的根目錄發布；`.nojekyll` 保持原始靜態檔案。更新時先在新分支開發，驗證後合併到 `main`，再使用 SSH 推送；GitHub 會更新公開入口。

公開 repository 不應放登入密碼、API key、私人備份、真實主機設定或個資。第三方程式的保留聲明見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
