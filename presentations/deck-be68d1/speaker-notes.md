# 網站服務架構入門｜講稿大綱

40 頁零基礎教材，從 HTTP Server、systemd 到 Nginx 反向代理，讓網站從手動執行變成可長期對外服務的系統。IP、網域（`lesson.internal`）、日誌與指令輸出皆為教學示意。網址加 `#p頁碼` 可直接開啟指定頁，例如 `#p16`。

## 1. 封面

預告最後要完成的架構：瀏覽器經過 Nginx 到 HTTP Server，systemd 在旁管理，log 留下紀錄。三層依序是 HTTP Server、systemd、Nginx。

## 2. 第一層：HTTP Server

問題：如何讓別人存取我的網頁？本層談 Client／Server、請求與回應、網址拆解，最後動手啟動第一個 HTTP Server。

## 3. 把網站想成一間餐廳

瀏覽器是客人、HTTP 是點餐語言、HTTP Server 是廚房、IP 是餐廳地址、Port 是櫃檯編號。一來一回的 Request／Response 就是一次 HTTP 溝通。

## 4. HTTP 狀態碼

200 成功、404 找不到、500 伺服器錯誤、502 中間人聯絡不到後端（第三層會遇到）。2xx 成功、4xx 客人端問題、5xx 伺服器端問題。

## 5. 請求與回應

拆解 `GET /index.html` 請求與 `200 OK` 回應的各個部分。強調 HTTP Server 不一定是一台獨立電腦，也可以只是一個正在執行的程式。

## 6. 拆解一個網址

協定、IP 或網域、Port、路徑，像一張完整的點餐單。HTTPS 是加密的 HTTP；省略 Port 時 http 用 80、https 用 443。

## 7. 一台電腦，多個服務

同一台電腦可用不同 Port 開多個服務。說明 127.0.0.1／localhost 只有本機能連，0.0.0.0 代表所有網路介面都聽。

- 帶走重點：在 A 電腦打 localhost，連到的是 A 自己。

## 8. 動手：第一個 HTTP Server

建立首頁、用 `python3 -m http.server 8000 --bind 0.0.0.0` 啟動、瀏覽器打開；再用 `curl -v` 對照上一頁的請求與回應原文。

## 9. 這時候會遇到的問題

關掉終端機服務就停、重開機要手動啟動、當掉沒人知道、錯誤訊息事後查不到。所以需要一位「店長」：systemd。

## 10. 第二層：systemd

問題：怎麼讓網站自己上班，倒了還會自己爬起來？本層談 unit file、start／enable 與 journalctl。

## 11. systemd 是什麼

Linux 開機後第一個啟動的程式，負責開機自啟動、自動重啟、透過 journald 收集 log。只要交一張「員工資料卡」（unit file）。

## 12. systemd 管理所有服務

SSH、資料庫、nginx 都是它管的服務。四個功能：開機啟動、背景執行、自動重啟、日誌記錄。我們要把自己的程式也登記成服務。

## 13. 動手：寫 unit file

寫 `/etc/systemd/system/demo-web.service`。新手常踩的坑：帳號要換成自己的、路徑要寫完整（systemd 不認得 `~`）、加 `python3 -u` 避免輸出緩衝、註解要獨立一行。

## 14. unit file 的三個區段

[Unit]、[Service]、[Install] 各設定的意義。提醒 `After=network.target` 只代表排序，不保證外部網路可用。

## 15. Restart 設定

always 不管怎麼結束都重啟，on-failure 只在異常退出時重啟。管理員自己 `systemctl stop` 不會觸發重啟；短時間連續失敗太多次會停止重試。

## 16. systemctl 常用指令

daemon-reload、enable --now、status、restart、stop、disable。改了 unit file 的順序：修改 → daemon-reload → restart。

## 17. start 和 enable 不一樣

start／stop 管「現在」，enable／disable 管「以後開機時」；enable --now 兩者都做。用 is-enabled 與 is-active 確認。

- 帶走重點：這是新手最容易搞混的一頁。

## 18. log 是怎麼被收集的

程式的 stdout／stderr 由 journald 自動收集，再用 journalctl 查詢。程式沒印出來的事件，日誌裡也不會有。

## 19. journalctl 常用指令

-f 即時追蹤、-n 最後幾行、--since 時間範圍、-p err 只看錯誤、-b 本次開機、--disk-usage 查佔用空間。按 Ctrl+C 只停止追蹤，不會停掉網站。

## 20. 讓 log 重開機後也留著

在 journald.conf 設定 `Storage=persistent` 與 `SystemMaxUse=500M`，重啟 journald 並 flush。這個設定影響整台主機，有上限就會輪替刪舊紀錄。

## 21. 又遇到新問題

網址還要加 :8000、多個服務無法共用網址、HTTPS 要各自處理、程式直接暴露在網路上。所以需要站在大門口的「接待員」：Nginx。

## 22. 第三層：Nginx 反向代理

問題：怎麼讓所有人都從同一個大門進來？本層談反向代理觀念、設定、分流、log、502 與 HTTPS。

## 23. 反向代理的觀念

正向代理替客人跑腿，反向代理替餐廳接客。客人只看到大門，不知道後面有幾個廚房。

## 24. Nginx 站在大門口的好處

網址不用加 port、一個入口多個服務、HTTPS 只設定一次、後端只聽本機比較安全、靜態檔案更快。可用 → 逐一切換。

## 25. 有沒有反向代理的差別

沒有反向代理時靠不同 port 區分、每個服務自己面對外界；有反向代理時每個服務一個網域、都走 Nginx 的 80／443。

## 26. 步驟 1：後端只聽本機

把 demo-web 的 ExecStart 改成 `--bind 127.0.0.1`，daemon-reload 後重啟。外面的人只能走正門。

## 27. 步驟 2：寫 Nginx 設定檔

在 `/etc/nginx/conf.d/demo-web.conf` 寫 server 區塊與 proxy_pass。conf.d 底下的 .conf 會被主設定自動讀取。`.internal` 是保留給內部網路的網域。

## 28. 看懂 Nginx 設定

server、listen、server_name、location、proxy_pass、proxy_set_header 六個部分。proxy_pass 最重要：請代替客人去問本機 8000 號櫃檯。

## 29. 轉發標頭

proxy_set_header 像轉交單：Host、X-Real-IP、X-Forwarded-For、X-Forwarded-Proto。沒有它，後端 log 每筆都是 127.0.0.1。轉交單可被造假，後端只該信任 Nginx 交來的。

## 30. Nginx 怎麼決定轉給誰

先看 Host 標頭找 server_name，再看路徑找 location，最後依 proxy_pass 轉給後端；都不符合就交給預設 server。

## 31. 多網域設定與 DNS

三組 server 都聽 Port 80 也不衝突，因為由同一個 Nginx 依網域分流。DNS 負責找到 Nginx，Nginx 負責找到後端。

## 32. 步驟 3：啟用與測試

移除預設歡迎頁、`nginx -t` 檢查語法、`systemctl reload nginx` 套用，再用 curl 帶 Host 標頭測試。reload 不中斷服務，restart 會短暫中斷。

## 33. 用瀏覽器打開測試網域（選做）

沒有網域也能測：在執行瀏覽器那台電腦的 hosts 檔加上 `lesson.internal` 對應。說明 Windows hosts 檔位置。

## 34. Nginx 與後端的日誌

出問題時看哪一本：access.log 看所有請求、error.log 看 Nginx 錯誤、journalctl -u nginx 看服務啟停、journalctl -u demo-web 看後端輸出。

## 35. 現場製造一次 502

停掉 demo-web 後 curl 得到 502，看 error.log 的 Connection refused，再啟動恢復。讓學員親眼看到「接待員找不到廚房」。

## 36. 用 Cloudflare 加上 HTTPS

DNS 開啟 Proxy、建立 Origin 憑證並存到伺服器（私鑰只顯示一次）、改 Nginx 設定、加密模式設 Full (strict)。Origin 憑證只有 Cloudflare 信任，防火牆要開 443。

## 37. 收尾：把三層串起來

回到封面的架構圖，準備總結各自的職責與離上線還差什麼。

## 38. 三者的職責分工

HTTP Server 提供內容、systemd 管理生命週期、journald／journalctl 收集與查詢日誌、Nginx 接收與分配請求。systemd 在旁管理，但不在請求的路上。

## 39. 離正式上線還差什麼

正式的應用伺服器、全站 HTTPS、防火牆、最低權限帳號、身分驗證、系統更新、備份、監控、日誌保留政策。

## 40. 一句話總結三層

HTTP Server 是廚師、systemd 是店長、Nginx 是門口的接待。理解三者的職責比背指令更重要。
