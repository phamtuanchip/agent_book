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
- Một job hằng đêm từ đầu đến cuối: lịch → agent → PR nháp → thông báo, kèm ngân sách.
