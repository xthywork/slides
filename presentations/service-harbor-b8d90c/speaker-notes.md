# Service Harbor：用一個網頁管好區網裡的服務｜講稿大綱

41 頁零基礎教材，分五章：為什麼需要中控台、安裝與第一次登入、日常使用、管理遠端主機、維運。主機 IP、服務名稱、日誌與指紋皆為示意資料。網址加 `#p頁碼` 可直接開啟指定頁，例如 `#p20`。

## 1. 封面

預告最後的架構：瀏覽器透過 HTTP 連到 Dashboard，Dashboard 用本機指令管同一台主機的服務，用 SSH 管遠端主機。五章依序是觀念、安裝、操作、進階、長期維運。

## 2. 第一章：為什麼需要中控台

問題：三台主機、十個服務，怎麼知道是誰掛了？本章先建立服務、systemd、Port、日誌的觀念。

## 3. 痛點：一台一台登入去查

以前要逐台 SSH、逐個 `systemctl status`，每巡一輪好幾分鐘還要背指令；現在打開一個網頁，紅色那張卡片就是答案，當場可以重啟。

## 4. Service Harbor 能做的四件事

看燈號（Running／Stopped／Failed）、下令（Start／Stop／Restart，先確認）、翻日誌（即時追蹤、篩選、複製）、敲門（檢查 Port 連不連得到）。不需資料庫或前端建置，以一般帳號執行。

## 5. 服務、systemd、unit 是什麼

服務是船、systemd 是船長、unit 檔是航行說明書、systemctl 是對船長喊話。Service Harbor 只管理已存在的 unit，不會替你寫 unit 檔。

## 6. user scope 和 system scope

user scope 是私人船，帳號自己能控制、不用 sudo，未登入也要跑就開 linger；system scope 是公家船，控制需要管理員在 sudoers 逐條授權，沒列到的網頁按了也不會執行。

## 7. Port 與 TCP 敲門

Port 是門牌號碼，TCP 檢查就是去敲門。Open 代表連得上，Unreachable 代表連不上。

- 帶走重點：Open 不等於健康，門開了不代表網頁功能正常。

## 8. journal 日誌

所有服務的輸出都收進 journal，依服務和時間分類。Service Harbor 可看最近幾行、即時追蹤（SSE）、篩選，並複製最近 5／10／20 行回報問題。

## 9. 網站背後的架構

瀏覽器（原生 HTML／CSS／JS）同源呼叫 FastAPI 後端；後端以一般帳號執行，只跑 allowlist 內的固定指令（systemctl、journalctl、ssh），設定存在本機 JSON。

## 10. 第二章：安裝與第一次登入

一個腳本、四個問題，就能在區網打開它：要裝到哪台、用哪個帳號、開在哪個門牌？

## 11. 前置需求

Ubuntu + systemd（在 24.04.3 LTS 測過）、Python 3 與 venv／pip（或 uv）、OpenSSH client、一般帳號。安裝腳本拒絕 root，也不會自己裝 apt 套件，缺什麼會停下來告訴你。

## 12. clone 加 setup.sh

三行指令：clone、進資料夾、`bash scripts/setup.sh`（或 `setup-uv.sh`）。安裝器依序做前置檢查、linger、建 venv、寫入設定與 unit、啟用並連三次 HTTP 確認能開。

## 13. 安裝器的四個問題

登入密碼（輸入兩次，重跑可留白沿用）、監聽 IP（預設 0.0.0.0）、Port（預設 8765，範圍 1024–65535）、安裝模式（user 或 system）。最後列出摘要，輸入 y 才開始。

## 14. user 模式和 system 模式

兩種模式網站都以你的帳號執行；差別在 unit 放哪、由誰啟動、哪些步驟要 sudo。user 模式靠 linger 讓 Dashboard 開機就啟動。

## 15. 0.0.0.0、連線網址與防火牆

0.0.0.0 是「全部都接」，不是要你連的地址；照安裝器列出的區網網址打開。只監聽 127.0.0.1 時其他電腦連不到。有 UFW 時，由管理員只放行可信網段。

## 16. 安全底線

它走 HTTP，像寄明信片，密碼和 cookie 沿路都看得到。只在私人區網、VPN 或正確設定的 HTTPS 反向代理後使用；不要放上公開網路、不要設 Port forwarding、不要在公共 Wi-Fi 用。

- 帶走重點：設了密碼不等於有加密。

## 17. 第三章：日常使用

登入之後每天要看哪裡、按哪裡？五個頁面各管一件事。

## 18. 五個頁面總覽

Overview 瞭望台、Services 船隊清單、Open ports 敲門紀錄、Hosts 其他港口、Add service 登記處。

## 19. Add service：把服務登記進來

Host 欄決定類型：有 unit 的服務先唯讀確認 unit 存在才加入，之後有完整功能；外部網站只有連結，可加連通檢查；也可以只記名字。不會替你建立或啟動 unit。

## 20. Services：卡片、篩選、啟停

上排數字可點來篩選（例如只看 Failed），也能依主機、狀態、分類、scope、最愛篩選。啟停前一定先跳確認視窗；停掉 Dashboard 自己會短暫斷線。

## 21. Status 和 Log

Status 就是 `systemctl status` 的輸出；Log 打開詳情就自動即時追蹤，可搜尋、篩嚴重程度、複製、暫停。只有登記了 unit 的服務才有。

## 22. 連通檢查：Disabled、HTTP、TCP

Disabled（預設）不發請求；HTTP／HTTPS 對 Open URL 發 GET，2xx、3xx、401／403 都算有人在，不跟轉址、不帶 cookie、不略過憑證錯誤；TCP 直接敲指定的主機與 Port。

## 23. 燈號顏色規則

紅燈 Failed 最優先；systemd 說在跑但連不到是黃燈；Stopped 是灰燈，若連通也異常會另掛黃色小標；沒有 unit 的外部網站檢查失敗顯示黃燈。沒開連通檢查的服務不會因為記了 Port 就被算成異常。

## 24. Open ports 和手動 Port

列出所有記錄的 Port 與敲門結果。來自服務的 Port 只能看，要回 Services 編輯；手動 Port 可直接修改刪除。它不會掃描主機上有哪些門。

## 25. Live 與鈴鐺追蹤

預設不自動刷新，登入、切頁、按 Refresh 時才查。Live 每 3 秒只查目前選取的那一項；鈴鐺在指定時間內每 5 秒查一次，Overview 顯示倒數。原因是遠端每查一次都要走 SSH。

## 26. Overview：需要注意與最愛

每天先看這頁：Needs attention 集中出錯與連通異常、最愛捷徑、追蹤倒數、主機與 Port 摘要。

## 27. 第四章：管理遠端主機

用一把專用鑰匙安全登上別的港口：怎麼讓 Dashboard 登上別台，又不交出萬用鑰匙？

## 28. 公鑰和私鑰：通行證比喻

私鑰是正本，永遠留在 Dashboard，沒有下載 API；公鑰是影本，登記到遠端專用一般帳號的 authorized_keys。私鑰沒有密碼保護，所以 data/ 的備份要私密保管。

## 29. 把公鑰放進 authorized_keys

Hosts 頁 Generate key → Copy key，登入遠端專用帳號，建立 `.ssh` 並設好權限，把公鑰貼在檔案最後。行首加 `restrict` 可關掉終端機與轉送，但帳號本身權限仍有效。

## 30. 核對主機指紋

網頁掃得到指紋，但不能證明對方就是那台；要從主機 console 用 `ssh-keygen -lf` 對答案。一樣才勾選已核對並 Trust host，不一樣就不要信任。位址、Port 或 host key 變了都要重新核對。

## 31. Add host 與 Check connection

填名稱、IP、SSH 帳號與 Port 後按 Check connection，驗收免密碼登入、systemd 與 system journal。讀不到 journal 請管理員加入 systemd-journal 群組；要管遠端 user 服務需開 linger。

## 32. 精確 sudoers

不給萬用鑰匙：一個 unit、一個動作、一條規則，用 `visudo -f` 寫入並 `visudo -c` 檢查。網頁不會自動提權；user scope 不需要。

## 33. 它在遠端到底執行了什麼

只有固定指令：檢查連線、讀狀態、看 Status、讀 Log、user／system 啟停。不開互動 shell、不轉送；TCP 檢查由 Dashboard 直接連。上限 50 台遠端主機、200 個自訂服務。

## 34. 第五章：維運

日子久了，怎麼更新、備份、重設、移除，出狀況時怎麼查？

## 35. 匯出與匯入服務設定 JSON

可匯出全部、最愛、某分類或單一服務；匯入先預覽，重複項選覆蓋或跳過。不含 SSH 金鑰、密碼與指紋；匯入不啟動服務、不連 SSH，新主機一律未信任。

## 36. 更新：在原目錄 git pull

先 `git status` 看有沒有自己改的檔案，fetch、看提交、`pull --ff-only`，再重啟服務。data/、密碼、金鑰、.venv 不在 Git 裡。不要重新 clone 蓋掉、不要跑 reset／uninstall、不要 reset --hard。

## 37. reset.sh 和 uninstall.sh

reset.sh 像換門鎖：重設密碼、IP、Port、模式，保留服務清單與金鑰。uninstall.sh 關掉整個管理處：刪除 unit、密碼、data/ 與金鑰，要輸入 REMOVE 才執行，執行前先備份；遠端公鑰要自己刪。

## 38. 備份 data/

GitHub 只存程式；data/ 裡有主機與指紋、服務設定、私鑰。備份含私鑰與密碼設定，要放在有權限控管或加密的地方，絕不推上 GitHub。

## 39. 常見問題排查

對照表：連不到、登入失敗（連錯 8 次限制 60 秒）、開機沒自動啟動、system 服務要密碼、看不到 journal、顯示 Unavailable（不等於 Stopped）、Port 不能改。

## 40. 職責分工

Service Harbor 只執行固定指令、不自己提權；主機管理員負責套件、linger、sudoers、journal 權限與防火牆；使用者負責登記、核對指紋、私密備份並只在可信區網使用。

## 41. 一句話總結

一個網頁看清整座港，每一個動作都有界線：看燈號、下令、翻日誌、敲門；鑰匙只給一把，門只開該開的那扇。
