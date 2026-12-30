# Repo Review

覆核日期：2026-07-26（全面）；2026-11-20（增量，`c7fd5c7..18906c9`）

覆核範圍：`v1.9.2`、Windows EXE、GitHub Actions、CodeQL、文件與發佈流程；增量覆核只看
v1.9.3 前後 43 個 commit 的程式與宣稱行為的文件。

## 2026-12-30 Windows 下載失敗與 GUI 進度覆核

- 在另一次授權下，使用 `649cb1bc56` 的下載模組重驗同支影片一次。伺服器仍回傳 HTTP 403。失敗碼 1 正確，無影片、暫存片段及完成紀錄。實際下載仍失敗，詳見[驗收紀錄](docs/COMPUTER_USE_VALIDATION.md)。
- `99bf7aed34` 修正非零退出及全批失敗誤報完成的問題。GUI 沿用 CLI 的批次條件，保留批次摘要、合法略過和部分成功。非整數的退出內容不直接回顯。先前的單檔進度也可能掩蓋最終錯誤，新增 6 個案例在修正前均失敗，修正後均通過。
- 228 項離線測試通過，含繁中與英文。Black、isort、flake8、py_compile、vermin、CLI 說明、Windows 建置與封裝清單核對均通過。尚待實機 GUI、受控登入與成功下載。未發布新版。

## 2026-12-28 Windows 1.9.3 單片驗收

- GitHub 正式 ZIP 的 SHA-256、CRC、根目錄唯一執行檔及 PowerShell 解壓均通過。`yt_fetch.exe --help` 實際會啟動 GUI 且不會自行退出。本輪已正常關閉該視窗。介面、受控登入及登入後下載均未驗收。
- `4eb3bde` 修正兩個可離線重現的問題。單支影片的提取結果沒有 `entries`，原先被誤判為空清單。現在只接受符合請求 ID 的影片，避免帶有播放清單的觀看網址擴大範圍。下載器回傳非零或拋出錯誤而全數失敗時，走既有錯誤處理。合法略過、候選補抓與權限檢查仍保留。
- Windows、Python 3.14.11，修正單片提取後以原始碼 CLI 嘗試一筆已授權、無登入的下載。HTTP 403，未產生影片或 archive 項目，舊的傳輸結果處理仍回傳 0。這次下載驗收失敗，未再次傳輸。後續的結束碼修正以合成錯誤驗證。
- 單片測試 5 項及傳輸錯誤 2 項皆先失敗再通過。完整 pytest 204 項通過，Black、isort、flake8、編譯及 Python CLI 說明通過。變更只在原始碼，未替換已發行的 ZIP。

## 2026-11-20 增量覆核

未發現安全類缺陷。確認的三項與兩項待驗證項目都已在 `6f3947c`（2026-11-20）修正，每項都有
修前紅、修後綠的回歸測試。獨立驗證另抓到 `6f3947c` 引入的兩個回歸，已在 `5fee9c6`
（2026-11-20）修正；`pytest` 195 passed。

| 項目 | 狀態 | 回歸測試 |
| --- | --- | --- |
| C1 `--include-shorts` 對 `@handle`／UC ID／純名稱無效（`normalize_channel_url` 先補 `/videos`） | 已修 `6f3947c`（2026-11-20） | `test_include_shorts_reaches_shorts_tab_for_handle_id_and_bare_name` |
| C2 頻道名稱等於 videos／shorts／playlists 被當成分頁 | 已修 `6f3947c`（2026-11-20） | `test_channel_named_exactly_like_a_tab_still_gets_videos_tab` |
| C3 PowerShell 5.1 `>` 產生的 UTF-16LE 清單檔讓 CLI traceback | 已修 `6f3947c`（2026-11-20） | `test_read_channels_file_accepts_powershell51_utf16`、`test_undecodable_channels_file_exits_with_message_not_traceback` |
| N1 `?si=` 與 `/featured`、`/live` 等分頁組出畸形網址 | 離線重現屬實（`@x?si=abc/videos`、`@x/streams/videos`），已修 `6f3947c`（2026-11-20）；`/streams` 視為明確分頁原樣使用。`6f3947c` 把單支 Shorts 網址 `/shorts/<id>` 變成 `/shorts/videos`（回歸），另 `/live/<id>`、`youtu.be/<id>` 原本就被補 `/videos`；單支影片網址一律原樣使用，已修 `5fee9c6`（2026-11-20） | `test_share_link_query_does_not_leak_tab_into_query_string`、`test_non_video_tab_is_replaced_not_nested`、`test_streams_tab_is_kept_as_explicit_choice`、`test_playlist_url_keeps_its_list_query`、`test_single_video_url_is_not_turned_into_a_channel_tab` |
| N2 批次把安全退出（exit 0）記為失敗，與單頻道語義不一致 | 離線重現屬實（全部安全退出 → 批次 1、單頻道 0）；依單頻道既有語義改記 `skipped`，已修 `6f3947c`（2026-11-20）。`6f3947c` 讓「一個略過＋一個失敗」回 0、掩蓋失敗（回歸）；規則改為至少一個失敗且無成功回 1，已修 `5fee9c6`（2026-11-20） | `test_batch_safe_exit_is_not_counted_as_failure`、`test_batch_skipped_plus_failed_without_success_exits_nonzero` |
| H1 `GITHUB_REPO` 仍為改名前的 `SanHsien/yt_fetch` | 已修 `6f3947c`（2026-11-20） | `test_update_check_points_at_current_repository_name` |
| H2 `freshness-hold` 無失效條件、掃整份 `pyproject.toml` | 未修：改的是依賴新鮮度政策的判準，需維護者決定放掉 Python 3.10 時的處理方式；目前 hold 有理由且正確 | — |
| H3 Dependabot `ignore >=0.8.1` 無上限，與自動過期的 deferral 不同步 | 未修：需先確認 GitHub `ignore` 是否也擋 security updates，無法離線驗證；改 workflow 設定非 trivial | — |

N1 在 `ROADMAP.md` 原列為等觸發條件的中期項目，修正後已刪除該列。真實下載對這些網址的
yt-dlp 行為仍屬使用者主持的 gate，本輪只以單元測試驗證組出的網址。

## 結論

- 本輪 review 的兩項 P1 與五項 P2 已修正，沒有仍阻擋目前 `main` 的程式問題。
- `v1.9.2` 已於 GitHub Release 發布：修正已授權內容候選被提早排除、安全收緊、依賴更新與
  CI／Release 工具鏈維護，沒有不相容介面變更。
- 自動測試、本機候選 EXE、正式 Release ZIP 與 GitHub 掃描均已重驗；真實下載、受控登入與帳號權限情境仍依
  `docs/COMPUTER_USE_VALIDATION.md` 由使用者主持，不能以 mock 或畫面 smoke 代替。

## 已修正問題

### P1：合法 cookies 下的會員／Premium 候選被提早排除

現在只有在實際提供可用 cookies 時，才保留 `subscriber_only`、`premium_only` 與
`needs_auth` 候選交由 YouTube 驗證帳號原有權限；私人與未列出影片仍一律拒絕。cookies
載入失敗回退公開模式後，`match_filter` 與候選準備也會立即恢復為公開內容規則。

- 修復：`ea75f8b`（2026-07-26）
- 回歸：有／無 cookies、私人內容永不嘗試、fallback 與完整下載協調流程

### P1：`--channel` 接受任意 HTTP／外部 URL

完整 URL 現在只接受 HTTPS 的 YouTube host（含 `youtu.be`），並拒絕 HTTP、外部主機、
內嵌帳密、非標準連接埠與無效 port；CLI 會以可理解錯誤與退出碼 2 結束。

- 修復：`ea75f8b`（2026-07-26）
- 回歸：合法 host、惡意相似 host、HTTP、credentials 與 port

### P2：受控 Chrome 與 cookies 權限過寬

Chrome CDP 現在只監聽 `127.0.0.1`，不再使用萬用 remote origin；Netscape cookies 匯出只
保留 `youtube.com`、`google.com`、`googlevideo.com` 及其子網域，排除其他瀏覽 cookies。

- 修復：`5e1715a`（2026-07-26）
- 回歸：loopback 啟動參數、萬用 origin 不存在、允許網域集合與第三方網域排除

### P2：已發布 EXE 的 `yt-dlp` 落後

依賴下限已更新至 `yt-dlp>=2026.7.4`，本機候選 EXE 的 About 也實際顯示內嵌
`yt-dlp 2026.7.4`；`imageio-ffmpeg 0.6.0` 仍為目前最新版。

- 修復：`3cee0f8`（2026-07-26）

### P2：缺少程式碼掃描基線

已新增 Python CodeQL `security-extended` workflow。第一輪掃描正確抓到測試中的三個
`py/incomplete-url-substring-sanitization` high alert；測試改為解析 Netscape 欄位並比較完整
網域集合，不再用 URL 子字串斷言。重新掃描成功，`main` 的 CodeQL open alerts 與 Secret
Scanning open alerts 都是 0。

- workflow：`5e1715a`（2026-07-26）
- alert 修正：`cb550d5`（2026-07-26）
- `v1.9.2` 發行 commit CodeQL run：`30192819270`
- `v1.9.2` 發行 commit 程式碼檢查 run：`30192819296`

### P2：依賴新鮮度排程可能長期誤報 `OK`

原流程先以無上限的 `>=` 規格安裝依賴，再把剛安裝的版本與 PyPI 最新版相比，通常會得到
相同版本，無法偵測 repo 的版本基線已落後。現在改為直接讀取 `pyproject.toml` 宣告基線；
PyPI 查詢失敗也會標為需要注意。另比照其他專案新增每週 Dependabot，補齊全部 Python
直接依賴、建置工具與 GitHub Actions。

- 修復：`b3a9117`（2026-07-26）
- 回歸：宣告基線解析、套件名稱正規化、落後判斷、查詢失敗與 Dependabot 排程設定

### P2：Dependabot 只開 PR，沒有自動風險判斷與核准

現在會先依套件生態系、依賴名稱、依賴類型、semver 幅度與變更檔案範圍分類；只有被必要
CI 直接覆蓋的結果能取得綁定 head SHA 的成功政策 Check。開發工具的 major 更新會實跑
對應工具，`setuptools`／`wheel` 會做乾淨 wheel build；執行期依賴、未覆蓋的發布工具、
Actions major 與無法確認的情況仍保留人工審查。

合併 workflow 另要求五平台 CI、Pre-commit、wheel build、CodeQL、Dependabot 作者、
`main` base 與相同 head SHA 全部成立，才提交 Approve review。全部依賴 PR 共用全域
concurrency queue；衝突或落後時只送一次 `@dependabot rebase`，在新 head 重跑 checks 後
再 squash merge。成功合併會同步關閉 PR 並刪除遠端分支，未合併的 PR 不會自動關閉。

- 修復：`bb30378`、`b72f3ba`、`b26770f`、`2a166ab`、`35fb6fb`、`95ca32b`
  （2026-07-26）
- 回歸：十種風險矩陣情境與 workflow 權限、作者、政策 Check、必要 checks、換頭保護、
  全域序列、rebase 去重、合併後關閉狀態

實跑時，Flake8 PR #10 與 Vermin PR #8 都在必要 checks 通過後由 `github-actions` 核准並
squash merge。其後逐一覆核原先被舊政策擋下的 isort #7、setuptools #9、Black #11、
pre-commit #12 與 pytest #13：五平台 CI／CodeQL 全綠，乾淨 Python 3.11 環境以指定版本
完成 149 tests、格式／靜態檢查、Pre-commit hook 與 wheel build，五個 PR 均已 Approve、
squash merge、關閉並刪除分支；#12、#13 也實際驗證同檔衝突後 rebase 再重跑 checks 的
序列流程。PyInstaller 仍須以 Windows EXE build 驗證，不納入一般自動核准。

後續閉環覆核發現，原流程只有 guarded auto-merge 會處理 PR，卻沒有可靠維護 freshness
issue：dispatch 缺 `actions: write`，人工合併 runtime dependency 不會立即重驗，並行 runs
也可能建立重複或過期 issue。現在自動合併以 explicit dispatch、人工 manifest 合併以
`main` push 重驗；freshness 使用單一 concurrency、確認最新 main SHA、列出 open Dependabot
PR，並固定 reopen／更新、指派同一 tracker。追蹤依賴最新且沒有 open PR 才關閉。

最終跨 repo 覆核再發現，人工審查 PR 在開啟或未合併直接關閉時仍不會即時重驗；現在
`dependabot-review.yml` 對 opened／reopened／synchronize／ready-for-review／closed 都會
dispatch freshness，closed 不再執行分類或修改已關閉 PR。此路徑只使用 base 上的受信任
workflow，不 checkout 或執行 PR 程式碼。

- 修復：`d533fc9`（2026-07-26）

- 修復：`3ed4cc9`（2026-07-26）
- 回歸：dispatch 權限、label bootstrap、人工合併 trigger、concurrency、stale SHA 防護、
  fixed tracker reopen 與 open PR close gate

實際以三個並行 Dependabot PR 重驗時確認，GitHub concurrency 最多只保留一個 pending run，
所以事件本身不能當完整 FIFO。後續改為任何 check／dispatch 觸發都重掃 auto-merge label
queue，按 PR number 選最前一筆，較舊事件被取消也不會遺失 PR。

- 修復：`b31fd9c`（2026-07-26）
- 回歸：全域 queue 掃描、排序選取、無候選安全停止，以及成功 workflow_run 無 PR metadata
  時仍會啟動 reconciler

### 其他本輪修正

- `download/`、CLI 數值邊界、Release ZIP 驗證與桌面驗收基線：`cafb8c6`
  （2026-07-26）。
- GitHub Actions `checkout`／`setup-python` 升級至 v7：`b90816f`
  （2026-07-26）。
- Release workflow 升級 `upload-artifact@v7`、`action-gh-release@v3`：`3cee0f8`
  （2026-07-26）。
- 忽略依賴新鮮度 Markdown 報告，避免維護產物誤入 Git：`acf1f65`
  （2026-07-26）。

## 對先前 review 的更正

- `build_ytdlp_options()` 沒有重複組裝 options；目前只有一個集中建構入口，原「重複設定」屬
  誤判，因此沒有為了對清單而改動程式。
- Tkinter 的 UI Automation tree 仍以容器節點為主，但 Computer Use 可使用每次重抓的畫面
  做安全 fallback。候選 EXE 的最大化繁中／英文畫面、About、表單防呆都已實測，未發現文字
  截斷、重疊或錯誤版本資訊；這是已知工具限制，不是本版 GUI defect。

## 本次驗證

| 類別 | 結果 | 證據 |
| --- | --- | --- |
| pytest | PASS | 151 passed |
| black / isort / flake8 / pre-commit | PASS | 全部通過；Pre-commit 第二遍無修改 |
| wheel build | PASS | `setuptools 83.0.0` 建置 `yt_fetch-1.9.2-py3-none-any.whl` 成功 |
| py_compile / vermin / CLI help | PASS | vermin 最低需求 3.8，低於專案 3.10 基線 |
| 依賴新鮮度 | PASS | 手動觸發 run `30193431045`；`yt-dlp 2026.7.4`、`imageio-ffmpeg 0.6.0` 均為最新，無多餘 issue |
| Dependabot 排程 | PASS | GitHub 接受 pip／Actions 設定；舊混合 PR #5 已依新分組自動關閉並拆分 |
| Dependabot 自動判斷 | PASS | #8、#10 由 Actions 自動核准／合併；#7、#9、#11、#12、#13 完成實際審核、Approve、合併、關閉與刪分支，#12／#13 驗證 rebase 後重跑 checks；新版 Gate 安全停止已關閉 PR：run `30196029841` |
| Actions 核准權限 | PASS | default workflow permissions 維持 `read`；僅開啟 `can_approve_pull_request_reviews` |
| 本機 PyInstaller 候選 | PASS | `dist/yt_fetch.exe` 成功建置，非空 |
| 本機候選 Windows GUI smoke | PASS | 啟動、繁中／英文切換、About 顯示 `1.9.2`／`yt-dlp 2026.7.4`、`count=0` 阻擋、正常結束 |
| GitHub 程式碼檢查 | PASS | 自動化實作 tip run `30196028150`，五個 OS／Python jobs 全數成功；Ubuntu 3.12 的 Pre-commit 與 wheel build 皆成功 |
| GitHub CodeQL | PASS | 自動化實作 tip run `30196028187`；open alerts 0 |
| GitHub Secret Scanning | PASS | open alerts 0 |
| GitHub Release workflow | PASS | run `30192870967`；Windows build 與 publish 成功 |
| 正式 Release ZIP | PASS | ZIP 55,060,574 bytes；SHA-256 `e10d75d1c00ac92ba1112a2439b7d9e4b1909c2f107049776c5c0f311665e9ff`；checksum、CRC、唯一根目錄 EXE 與 `Expand-Archive` 均通過 |
| 正式 Release EXE GUI smoke | BLOCKED | 啟動網路下載取得的新軟體須由使用者在 Computer Use 操作當下確認；不以本機候選結果冒充 |
| 真實公開下載與冪等 | BLOCKED | 尚未由使用者提供本輪授權測試頻道 |
| 已授權會員／登入／拒絕情境 | BLOCKED | 必須由使用者親自登入並主持 |

## 發佈結果與剩餘使用者主持 Gate

1. `v1.9.2` tag 已指向發行 commit `929a580`，GitHub Release 已發布。
2. Release workflow、正式 ZIP 與 `.sha256` 已驗證；Release 頁面已補齊重點變更、已知限制與
   完整 checksum。
3. 正式 Release EXE GUI smoke 仍須使用者在啟動該新下載程式的操作當下明確確認。
4. 真實下載與登入情境維持 `BLOCKED`，直到使用者以自己的公開／已授權內容主持驗收。

本文件維持 latest-only；上述為本次實際發佈結果，不另保留過期候選結論。
