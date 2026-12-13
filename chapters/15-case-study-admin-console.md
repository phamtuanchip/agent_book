# 15. Tình huống thực tế: trang quản trị web do agent xây

**Trạng thái:** Nháp · **Mục tiêu:** một ví dụ từ đầu đến cuối dùng tới mọi chương: từ một yêu cầu nghe rất đơn giản
("cho tôi xem log trên điện thoại") tới một dịch vụ có khóa, có sổ và có nút ngắt, được agent xây và được người duyệt.

> **Trong chiếc xe.** Táp-lô của chủ xe hiện đèn cảnh báo nhưng không có cách nào mở nắp capô. Chương này thêm một cửa
> bảo dưỡng có khóa: vào được khoang máy, nhưng chỉ chủ xe, có chuông báo động, sổ nhật ký và nút ngắt khẩn. Chương
> cũng kể một sự cố có thật trong lúc xây: một chiếc xe được cử đi nhưng không bao giờ giao hàng về.

> Tình huống được kể lại ở dạng tổng quát: mọi tên máy, tên miền và địa chỉ e-mail trong chương là ví dụ
> (`my-dashboard`, `example.com`). Code đi kèm nằm ở [`code/admin`](../code/admin), có test, chạy không cần API key.

## Câu chuyện

Chủ dự án có một dashboard theo dõi cá nhân như ở [chương 16](16-practice-project-ai-orchestration.md): Live Map các
agent, lịch sử, sức khỏe máy chủ. Dashboard **chỉ đọc**. Khi đèn "ổ đĩa sắp đầy" sáng lúc nửa đêm, muốn đọc log vẫn phải
mở máy tính, bật VPN, SSH vào máy chủ. Yêu cầu gửi cho agent viết code rất ngắn:

> Thêm tab **Admin** vào dashboard để tôi xem log và khởi động lại dịch vụ, từ máy tính và từ điện thoại.

Câu này nghe như một tính năng giao diện. Thực ra nó biến một màn hình chỉ đọc thành **một cửa vào máy chủ**. Mọi
quyết định dưới đây xoay quanh một câu hỏi: *nếu cửa này bị người khác mở, họ làm được gì?*

## Kiến trúc cuối cùng

```text
 Điện thoại / máy tính
        │  HTTPS
        ▼
 ┌──────────────────────────┐   vùng biên: đăng nhập một lần, ký JWT
 │ Identity proxy           │   (dịch vụ xác thực của cloud, hoặc proxy tự host)
 └──────────┬───────────────┘
            │  chỉ chuyển tiếp tới 127.0.0.1, kèm Authorization: Bearer <JWT>
   ┌────────┴───────────────────────────────────────────────┐
   │ Máy chủ                                                │
   │  ┌──────────────────────┐    ┌──────────────────────┐  │
   │  │ watchtower :8765     │    │ admin :8766          │  │
   │  │ CHỈ ĐỌC              │    │ tiến trình riêng     │  │
   │  │ Live Map, lịch sử    │    │ guard → action → sổ  │  │
   │  │ cảnh báo có link     │───▶│ /alert/<id>          │  │
   │  └──────────────────────┘    └─────────┬────────────┘  │
   │                                        │ danh sách hành động cố định
   │                        log cho phép ◀──┤──▶ systemctl restart <dịch vụ cho phép>
   │                                        ▼
   │                              ~/.admin-audit.jsonl  ·  ~/.admin-disabled (nút ngắt)
   └────────────────────────────────────────────────────────┘
```

So với [sơ đồ chi tiết ở chương 18](18-agent-platform-architecture.md), đây là một bản rất nhỏ của cùng ý tưởng: vùng
biên (identity proxy), mặt phẳng đọc (watchtower), mặt phẳng hành động (admin) tách thành tiến trình riêng, và sổ kiểm
toán ở tầng dữ liệu.

![Trang Admin mở từ cảnh báo "disk-low": hành động tail_log đã được chọn sẵn và kết quả hiện bên dưới](../assets/admin-console.png)

## Các quyết định thiết kế (và chương mà mỗi quyết định minh họa)

| # | Quyết định | Vì sao | Chương | Trong code |
|---|---|---|---|---|
| 1 | Admin là **tiến trình riêng**, dashboard vẫn chỉ đọc | Lỗi ở trang xem không bao giờ thành lỗi chạy lệnh; tắt admin không làm mất táp-lô | [7](07-guardrails-and-security.md), [18](18-agent-platform-architecture.md) | `admin/server.py` |
| 2 | Chỉ nghe `127.0.0.1`; đường vào duy nhất là identity proxy | Không có cổng nào mở thẳng ra Internet | [7](07-guardrails-and-security.md) | `make_server` |
| 3 | **Kiểm tra JWT ở chính dịch vụ**, không tin proxy một cách mù quáng | Một request đi vòng qua proxy (cấu hình sai, tiến trình khác trên máy) vẫn bị chặn | [7](07-guardrails-and-security.md) | `Guard.identity`, `verify_hs256` |
| 4 | Allowlist e-mail sau khi đã xác thực | Đăng nhập được không có nghĩa là được phép | [7](07-guardrails-and-security.md), [14](14-human-in-the-loop-and-governance.md) | `allowed_emails` |
| 5 | Kiểm tra **Origin + CSRF** cho mọi request thay đổi | Một trang khác không thể khiến trình duyệt của chủ bấm hộ | [7](07-guardrails-and-security.md) | `Guard.check_write` |
| 6 | **Nút ngắt khẩn** là một file: có file thì mọi request trả 503 | Tắt được từ SSH, từ một agent, từ một script cảnh báo; bật lại phải là người | [11](11-reliability.md), [14](14-human-in-the-loop-and-governance.md) | `kill_file` |
| 7 | **Danh sách hành động cố định**, đối số được kiểm tra, không có chuỗi lệnh từ request | Không có gì để chèn lệnh (*command injection*); `systemctl` nhận danh sách đối số, không qua shell | [7](07-guardrails-and-security.md) | `admin/actions.py` |
| 8 | "Cảnh báo → lối tắt → sửa": URL mang **ID cảnh báo**, không mang lệnh | Một link trong chat hay e-mail không thể khiến chủ chạy thứ họ chưa đọc | [7](07-guardrails-and-security.md), [9](09-observability.md) | `/alert/<id>`, `for_alert` |
| 9 | Sổ kiểm toán ghi **ai, làm gì, kết quả**, ghi trước và sau khi làm, **không ghi output** | Lần ra sự cố mà không biến sổ thành nơi rò rỉ bí mật | [9](09-observability.md), [14](14-human-in-the-loop-and-governance.md) | `admin/audit.py` |
| 10 | Mặc định **chạy thử** (*dry run*); bật thật bằng `ADMIN_LIVE=1` | Bản đầu tiên không thể làm hỏng gì | [12](12-evals-and-testing.md) | `Actions.dry_run` |
| 11 | Cấu hình và bí mật đọc từ biến môi trường | Repo công khai không chứa khóa | [7](07-guardrails-and-security.md) | `admin/__main__.py` |

### Về "terminal web đầy đủ quyền"

Bản đầu tiên của dự án thật làm đúng điều chủ dự án yêu cầu: một **terminal web** đầy đủ quyền (một PTY cục bộ chạy
trong `tmux`, nên tab sống sót khi điện thoại mất sóng). Mọi lớp khóa ở trên vẫn áp dụng. Code mẫu của sách chọn
**danh sách hành động** vì hai lý do: nó an toàn hơn cho người mới chép lại, và nó cho thấy một điều hay bị bỏ qua:
phần lớn việc lúc nửa đêm chỉ là ba bốn hành động lặp lại. Chỉ mở rộng thành terminal khi danh sách cứ dài ra mãi,
và khi khóa, sổ và nút ngắt đã được chứng minh bằng test.

### Những gì nút ngắt không làm

Nút ngắt chặn **request mới**. Nó không dừng một lệnh `restart` đang chạy, không thu hồi JWT đã cấp, không tắt identity
proxy. Trong sự cố thật, bạn cần cả ba: tạo file ngắt, tắt tiến trình admin, và thu hồi phiên ở identity proxy. Ghi ba
bước đó vào runbook trước khi cần tới.

## Sự cố trong lúc xây: chiếc xe không bao giờ về

Tab Admin được xây bằng agent. Việc được giao cho **một agent chạy trên cloud** (môi trường từ xa, chạy không cần người
trông, [chương 13](13-unattended-agents.md)) với chỉ dẫn "làm xong rồi mở PR". Giữa chừng, phiên bị treo. Container bị thu hồi. **Không có gì được push.** Toàn bộ việc, gồm cả phần test đã viết, biến mất.

Phân tích sau sự cố (*post-mortem*), không đổ lỗi:

| Câu hỏi | Trả lời |
|---|---|
| Chuyện gì xảy ra? | Agent từ xa giữ toàn bộ việc trong container tới tận cuối; container không bền |
| Vì sao không ai thấy sớm? | Không có gì báo một session im lặng quá lâu; người giao việc không theo dõi |
| Vì sao mất hết? | Chỉ dẫn chỉ nói "push ở cuối"; không có điểm lưu giữa chừng |
| Sửa gì? | Chạy lại **cục bộ**, với chỉ dẫn bắt buộc commit và push **sau mỗi bước nhỏ** có test xanh; thêm cờ `STUCK?` vào Live Map ([chương 16](16-practice-project-ai-orchestration.md), Lab 3) |

Bài học khái quát ([chương 4](04-multi-agent.md), [chương 11](11-reliability.md)): **việc giao đi chỉ an toàn khi kết
quả trung gian rời khỏi người làm**. Với agent, "rời khỏi" nghĩa là một commit đã push, một file trong kho lưu trữ, một
dòng trong sổ. Một agent chạy rất lâu mà chưa để lại gì bên ngoài là một chiếc xe chở hàng không có giấy giao nhận.

## Agent đã được dùng thế nào

| Bước | Ai làm | Ghi chú |
|---|---|---|
| Viết yêu cầu và danh sách khóa (bảng trên) | Người | Agent đề xuất thêm, người chọn |
| Viết test trước cho guard, actions, audit | Agent, người review | Test là hợp đồng ([chương 12](12-evals-and-testing.md)) |
| Viết code cho tới khi test xanh | Agent | Hook `guard_bash.py` chặn lệnh nguy hiểm trong lúc làm ([chương 8](08-hooks.md)) |
| Review bảo mật | Một subagent `reviewer` chỉ có quyền đọc, rồi người | Đưa cho reviewer một danh sách lỗi kinh điển cần dò, như `alg: none` ([chương 3](03-defining-agents.md)) |
| Bật `ADMIN_LIVE=1` trên máy thật | Người | Không giao cho agent ([chương 14](14-human-in-the-loop-and-governance.md)) |

Lỗi `alg: none` đáng biết. Một hàm kiểm tra JWT viết vội thường đọc thuật toán từ chính header của token; khi đó một
token với `"alg": "none"` và chữ ký rỗng sẽ được chấp nhận (OWASP mô tả lỗi này). Code mẫu không bao giờ để token
tự chọn thuật toán, và có một test riêng cho đúng lỗi này (`test_alg_none_is_refused`). Đây là loại lỗi nên ghi sẵn
vào chỉ dẫn của subagent review.

## Chạy thử

```bash
cd code
python3 -m unittest tests.test_admin -v           # 10 test, offline
```

Chạy thật cần một identity proxy phía trước; để thử cục bộ, tự ký một token bằng `admin.guard.sign_hs256` và gửi kèm
header `Authorization`. Đọc `code/admin/__main__.py` cho danh sách biến môi trường. Không bao giờ đặt `ADMIN_JWT_SECRET`
trong repo.

## Danh sách test

| Test | Chứng minh điều gì |
|---|---|
| `GuardTest.test_identity_checks` | Thiếu token, sai chữ ký, hết hạn, sai audience → 401; không có trong allowlist → 403 |
| `GuardTest.test_alg_none_is_refused` | Token không chữ ký bị từ chối |
| `GuardTest.test_kill_switch` | Có file ngắt → 503, kể cả với token hợp lệ |
| `GuardTest.test_write_needs_origin_and_csrf` | Sai Origin hoặc thiếu CSRF → từ chối |
| `ActionsTest.test_tail_log_reads_last_lines_only_inside_folder` | Chỉ 200 dòng cuối; `../`, đường dẫn tuyệt đối, file ẩn bị chặn |
| `ActionsTest.test_restart_only_allowlisted_and_dry_run` | Dịch vụ ngoài danh sách bị chặn; mặc định chỉ chạy thử |
| `ActionsTest.test_unknown_action_and_extra_args` | Không có hành động "shell"; đối số lạ bị chặn |
| `ActionsTest.test_alert_maps_to_action_not_command` | ID cảnh báo ánh xạ tới hành động, không tới lệnh |
| `ServerTest.test_end_to_end_with_audit` | Toàn bộ đường đi qua HTTP thật; sổ ghi đúng chuỗi kết quả và không chứa output |

## Lỗi thường gặp

- **Tin header từ proxy mà không kiểm tra**: ví dụ tin `X-Forwarded-Email`. Bất kỳ ai gửi được request tới cổng nội bộ
  cũng giả được header đó. Kiểm tra chữ ký ở origin.
- **Đặt lệnh trong URL** cho tiện (`/run?cmd=...`): mỗi link trở thành một lệnh chờ người bấm.
- **Ghi output vào sổ kiểm toán**: log ứng dụng thường chứa token, e-mail, dữ liệu khách hàng.
- **Gộp admin vào dashboard**: một lỗi XSS trên trang xem trở thành quyền chạy lệnh.
- **Để agent bật chế độ thật**: bước làm thay đổi máy thật cần một người, và một dòng trong sổ.

## Nguồn

- OWASP Cross-Site Request Forgery Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- OWASP JSON Web Token Cheat Sheet (thuật toán `none`, kiểm tra `aud`, `exp`): https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html
- RFC 7519, JSON Web Token: https://www.rfc-editor.org/rfc/rfc7519
- Hook `PreToolUse` của Claude Code (chặn lệnh trong lúc agent làm việc): https://code.claude.com/docs/en/hooks
- Chạy Claude Code trên cloud và giới hạn của môi trường từ xa: https://code.claude.com/docs/en/claude-code-on-the-web

## Cần viết
- Biến thể terminal web (PTY + tmux) với cùng guard, cho người đọc muốn đi tiếp.
- Ví dụ cấu hình identity proxy cụ thể (một dịch vụ cloud và một proxy tự host) kiểm tra JWT RS256 bằng JWKS.
