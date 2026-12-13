# 13. Chạy agent không cần người trông: nền, worktree, cloud, lịch

**Trạng thái:** Nháp · **Mục tiêu:** người đọc chạy được agent ở chế độ nền một cách an toàn, và chọn được nơi agent
chạy.

> **Trong chiếc xe.** Có những chuyến giao hàng diễn ra ban đêm trong khi chủ xe ngủ. Việc đó cần một chiếc xe tự chạy
> được khi không ai trông, một làn đường riêng để không đâm vào xe khác, lộ trình và giờ giấc cố định, thẻ xăng có hạn
> mức, và một chiếc điện thoại chỉ đổ chuông gọi chủ xe khi có việc cần quyết định.

## Agent không người trông có thể chạy ở đâu

| Lựa chọn | Ai host | Mức cô lập | Vẫn chạy khi bạn gập laptop? | Trong chiếc xe |
|---|---|---|---|---|
| Agent nền cục bộ (Claude Code, Agent view) | Bạn | Cùng máy | Không | Đỗ trong gara nhà bạn, máy vẫn nổ |
| Cục bộ + **git worktree** | Bạn | Bản checkout riêng | Không | Một khoang riêng trong gara |
| Claude Code on the web / session trên cloud ([tài liệu](https://code.claude.com/docs/en/claude-code-on-the-web)) | Anthropic | Sandbox cloud cho mỗi session | Có | Xe từ đội xe của chính hãng |
| Agent trong CI ([GitHub Actions](https://code.claude.com/docs/en/github-actions)) | CI của bạn | Runner CI | Có | Chuyến giao bắt đầu khi có bưu kiện tới |
| Dịch vụ của riêng bạn trên **Agent SDK** | Bạn | Container của bạn | Có | Bãi xe của đội xe riêng bạn (chương 18-19) |
| **Managed Agents** (beta) | Anthropic, hoặc sandbox bạn tự host | Sandbox cho mỗi session | Có | Xe thuê kèm tài xế |

## Worktree: mỗi xe một làn

Git worktree là một bản checkout thứ hai của cùng repo ở thư mục khác, trên nhánh khác. Hai agent sửa song song khi đó
không ghi đè file của nhau được. Claude Code hỗ trợ chạy subagent trong một worktree tạm (`isolation: worktree` trong
file agent, chương 3).

Công việc của mỗi agent kết thúc dưới dạng một **nhánh**, do người hoặc một agent review merge vào. Không bao giờ để hai
agent không người trông cùng ghi vào một nhánh.

## Theo dõi và điều khiển từ nơi khác

- **Agent view** (`claude agents`, research preview) liệt kê các session chạy nền và trạng thái của chúng.
- **Remote Control** cho phép bạn theo dõi và điều khiển một session cục bộ từ ứng dụng Claude hoặc web
  ([remote control](https://code.claude.com/docs/en/remote-control)).
- Session trên cloud có thể theo dõi từ web và ứng dụng điện thoại.

Trong phép so sánh ô tô, đây là chiếc điện thoại của chủ xe: nó chỉ nên đổ chuông khi cần quyết định.

## Lịch và kích hoạt

| Kích hoạt | Lựa chọn của Claude |
|---|---|
| Đồng hồ ("mỗi đêm lúc 2 giờ") | Scheduled tasks và routines trong Claude Code ([routines](https://code.claude.com/docs/en/routines), [scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)); scheduled deployments của Managed Agents |
| Sự kiện (mở PR, gắn nhãn issue) | GitHub Actions / ứng dụng GitHub; webhook của bạn → bộ điều phối của bạn |
| Vòng lặp tự điều nhịp | `/loop` trong Claude Code |
| Hàng đợi job | Bộ điều phối của nền tảng bạn (chương 19) |

## Việc gì được chạy không cần người

Xếp hành động theo mức độ tệ của sai lầm và khả năng hoàn tác:

| Hành động | Không người trông? |
|---|---|
| Đọc code, tài liệu, log; viết báo cáo | Được |
| Sửa file trên một nhánh; chạy test; mở PR **nháp** | Được, trong sandbox, có ngân sách |
| Bình luận trên issue hoặc PR | Thường là được, có chân trang ghi rõ do agent viết và có giới hạn tần suất |
| Merge, deploy, thay đổi hạ tầng | **Không**: người duyệt (chương 14) |
| Gửi e-mail hay tin nhắn cho người khác, tiêu tiền, xóa dữ liệu | **Không** |

## Một job hằng đêm, từ đầu đến cuối

Ví von: một xe dịch vụ tự chạy ban đêm. Nó cần **một lịch** (giờ xuất phát), **một bình xăng có giới hạn** (ngân sách),
**một làn riêng** (nhánh riêng, không bao giờ chạy thẳng vào `main`), **một bãi đỗ chờ kiểm tra** (PR nháp) và **một tin
nhắn buổi sáng** (thông báo). Code đầy đủ ở
[`code/nightly/nightly.py`](https://github.com/phamtuanchip/agent_book/tree/main/code/nightly/nightly.py), dựng trên
nền tảng `garage` của chương 19:

```text
cron 02:17 ─▶ nightly.py ─▶ khóa (lock file) ─▶ kiểm ngân sách ─▶ agent fixer trên bản clone mới
                                   │                    │                        │
                                   │ đang có lần khác   │ hết tiền                │ có thay đổi
                                   ▼                    ▼                        ▼
                             thoát, báo lỗi      "SKIPPED", không chạy    commit lên nhánh garage/<job>
                                                                                 │
                                                       PR nháp (nếu có token) ◀──┘
                                                                                 │
                                                              một tin nhắn: trạng thái, chi phí, link
```

Từng bước và lý do:

| Bước | Trong code | Vì sao |
|---|---|---|
| Lịch | ở ngoài script: cron, systemd timer, `on: schedule` của GitHub Actions | Script chạy một lần rồi thoát; lịch là việc của hệ điều hành |
| Khóa | `Lock`: file `.lock`, coi là cũ sau 6 giờ | Một đêm chạy chậm không được gặp đêm sau trên cùng repo |
| Ngân sách | `Dispatcher.submit` ném `BudgetExceeded` | Hết xăng thì **báo** "SKIPPED", không lặng lẽ bỏ qua |
| Làn riêng | `GitWorkspace`: clone mới, nhánh `garage/<job>` | Agent không bao giờ chạm `main` |
| Giới hạn thời gian | `--timeout`, `asyncio.wait_for` | Xe kẹt giữa đường vẫn phải dừng |
| PR nháp | `POST /repos/{owner}/{repo}/pulls` với `"draft": true` ([GitHub REST](https://docs.github.com/en/rest/pulls/pulls)) | Nháp = "chưa được merge"; người duyệt mới chuyển nó sang sẵn sàng |
| Thông báo | `POST {"text": ...}` tới webhook ([Slack incoming webhooks](https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/)) | Một tin, ngắn: trạng thái, chi phí, link. **Không** dán toàn bộ đầu ra của agent |

Lịch bằng cron (chọn phút lẻ để tránh giờ tròn đông đúc; xem [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)):

```cron
17 2 * * *  cd /srv/agent_book/code && python -m nightly.nightly --repo git@example.com:team/app.git --budget 20 --github team/app >> /var/log/nightly.log 2>&1
```

Hoặc bằng GitHub Actions ([sự kiện `schedule`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)):

```yaml
on:
  schedule:
    - cron: "17 19 * * *"      # UTC: 02:17 giờ Việt Nam
jobs:
  nightly:
    runs-on: ubuntu-latest
    timeout-minutes: 40
    steps:
      - uses: actions/checkout@v4
      - run: pip install claude-agent-sdk && cd code && python -m nightly.nightly --repo "$GITHUB_WORKSPACE" --github "$GITHUB_REPOSITORY"
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          NIGHTLY_WEBHOOK_URL: ${{ secrets.NIGHTLY_WEBHOOK_URL }}
```

Trên Actions, mỗi lần chạy là một máy mới, nên file SQLite giữ ngân sách mất sau mỗi lần; muốn ngân sách theo tháng thì
đặt sổ ở chỗ lâu dài, hoặc dùng giới hạn chi tiêu trong Console. Workflow này chưa được chạy thử trong lúc viết sách.

**Chạy thật** (2026-12-13) trên một repo nhỏ có một test hỏng (`mean()` chia cho `len(xs) + 1`), không có token GitHub
và không có webhook, nên tin nhắn in ra màn hình:

```console
$ python -m nightly.nightly --repo /tmp/demo/remote.git --budget 5 --db nightly.sqlite3 --timeout 600
[nightly] REVIEW: job b571dc3a (fixer)
cost $0.0422, 5 turns; spent $0.04 of $5.00
branch garage/b571dc3afecb (no PR opened)
agent says: - `calc.py`
```

Mười giây, chưa tới năm xu. Nhánh `garage/b571dc3afecb` có đúng một thay đổi:

```diff
 def mean(xs):
-    return sum(xs) / (len(xs) + 1)
+    return sum(xs) / len(xs)
```

Job ở trạng thái `needs_approval`: một người vẫn phải xem và merge (chương 14). Phần PR nháp, webhook, hết ngân sách và
khóa chồng chéo được kiểm bằng test offline (`tests/test_nightly.py`, HTTP giả). Chi phí của đêm này hiện ngay trên ô
"chi phí mỗi việc" ở chương 10.

Những gì ví dụ này **chưa** làm, và bạn nên thêm trước khi tin nó:

- **Báo cả khi không chạy.** Cron hỏng thì không có tin nhắn nào, và im lặng trông giống "mọi thứ ổn".
  [`nightly/heartbeat.py`](https://github.com/phamtuanchip/agent_book/tree/main/code/nightly/heartbeat.py) đọc sổ và báo
  khi lần chạy gần nhất cũ hơn 26 giờ, khi không có lần chạy nào, hoặc khi một lần chạy kẹt ở `running` quá 2 giờ; mã
  thoát 1 để chính scheduler cũng thấy lỗi. Hãy chạy nó từ **một scheduler khác** với job hằng đêm (dòng cron khác, máy
  khác, hoặc lịch CI), để một scheduler hỏng không làm im lặng cả hai. Ví von: đèn báo "chưa bảo dưỡng" trên táp-lô sáng
  lên vì *không có* sự kiện, không phải vì có.
- **Giới hạn số PR mở.** Nếu không ai duyệt, mỗi đêm thêm một PR nháp; hãy bỏ qua khi PR của đêm trước chưa đóng.
- **PR nháp không phải lúc nào cũng có:** GitHub chỉ cho tạo PR nháp ở repo công khai với gói Free, hoặc cả repo riêng
  với gói Team/Enterprise Cloud ([tài liệu](https://docs.github.com/en/rest/pulls/pulls)). Nếu không được, mở PR thường
  kèm nhãn "do-not-merge".

## Lựa chọn

```text
Việc cá nhân nhanh?                         → agent nền cục bộ (worktree nếu có sửa file)
Phải sống sót khi gập laptop?               → session trên cloud, CI, hoặc một dịch vụ
Kích hoạt bởi sự kiện trên repo?            → CI / ứng dụng GitHub
Người khác hay khách hàng sẽ dùng?          → nền tảng của bạn trên Agent SDK, hoặc Managed Agents
Không muốn host gì cả?                      → Managed Agents (kiểm tra yêu cầu lưu giữ dữ liệu)
```

## Lỗi thường gặp

- **Không người trông = không giới hạn.** Luôn đặt giới hạn lượt, ngân sách và thời gian.
- **Hai agent, một nhánh.**
- **Thất bại im lặng**: không ai nhận ra job hằng đêm đã ngừng chạy từ tuần trước. Hãy cảnh báo cả khi "không chạy".
- **Những lần duyệt không ai thấy**: agent chờ đầu vào lúc 3 giờ sáng là agent bị treo (chương 11).

## Cần viết
- Chạy job hằng đêm thật với PR nháp trên một repo GitHub thử nghiệm.
