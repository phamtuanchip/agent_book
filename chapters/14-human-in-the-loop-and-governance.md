# 14. Con người trong vòng lặp và quản trị

**Trạng thái:** Nháp · **Mục tiêu:** một nhóm (hoặc khách hàng của một nền tảng) có thể để agent làm việc mà không mất
kiểm soát, và chỉ ra được ai đã làm gì.

> **Trong chiếc xe.** Mỗi chiếc xe đều được đăng ký, mỗi tài xế đều có bằng lái, đội xe có hợp đồng bảo hiểm và quy
> chế, sổ nhật ký có thể bị kiểm toán, và một số việc (bán xe, lái ra nước ngoài) cần chữ ký của chủ xe. Đại lý thêm
> một lớp của riêng mình: ai được lái thử, xe nào được ra khỏi bãi, ai ký giấy tờ.

## Điểm duyệt

Đặt bước duyệt của con người cho những hành động **không đảo ngược được**, **hướng ra bên ngoài** hoặc **tốn kém**:

- merge, deploy, thay đổi hạ tầng hoặc quyền;
- tin nhắn gửi người khác (e-mail, chat, bình luận dưới tên một người);
- tiêu tiền, xóa dữ liệu, xuất dữ liệu.

Làm cho việc duyệt **có cưỡng chế**, không chỉ là phép lịch sự: agent không có quyền đó (một PR nháp nó không merge
được, một token không có quyền deploy), và giao diện duyệt cấp quyền cho đúng một hành động. Các cách nối dây:

| Cơ chế | Ở đâu |
|---|---|
| Callback `can_use_tool` / `permission_mode="default"` | Agent SDK: giao diện của bạn hỏi người dùng ([permissions](https://code.claude.com/docs/en/agent-sdk/permissions)) |
| Hook PreToolUse trả về `ask` | Claude Code và SDK |
| Sự kiện xác nhận công cụ / chính sách quyền | Managed Agents (`always_ask` trên một công cụ) |
| Bảo vệ nhánh, review bắt buộc, environment có người duyệt | Nền tảng Git, CI/CD |

Việc duyệt tốn công sức của con người. Nếu mọi người duyệt hết mà không đọc, nghĩa là điểm duyệt quá vụn: hãy chuyển
nó lên mức nhánh hoặc bản phát hành, không phải từng lệnh.

## Agent là code

Định nghĩa agent, skill, hook, prompt, cấu hình MCP và chính sách đều là code:

- giữ chúng trong git, review qua pull request;
- đánh phiên bản; mỗi lần chạy production ghi lại nó đã dùng phiên bản nào của từng thứ;
- test chúng (chương 12) trước khi thay đổi;
- giao cho chúng người chịu trách nhiệm.

Managed Agents lưu agent dưới dạng đối tượng có phiên bản; session ghim một phiên bản. Trong nền tảng của riêng bạn,
hãy lưu phiên bản hoặc commit hash của đặc tả agent trên mỗi job
([`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage) giữ đặc tả dưới dạng file vì lý do đó).

## Chính sách nhóm trong một trang (mẫu)

```text
CHÍNH SÁCH AGENT: <nhóm>                            người phụ trách: <tên>, review: <ngày>

1. Được dùng         Viết code trên nhánh, review, tài liệu, phân tích log, sinh test.
2. Không được        Thông tin xác thực production trong môi trường agent; dữ liệu khách hàng
                     trong prompt trừ khi đáp ứng quy tắc xử lý dữ liệu bên dưới.
3. Cần duyệt         Merge vào main, deploy, thay đổi hạ tầng, tin nhắn gửi khách hàng,
                     mọi khoản chi trên $<N> mỗi lần chạy.
4. Công cụ           Agent nhận công cụ tối thiểu cho vai trò (xem agents/*.md).
                     bypassPermissions chỉ trong container CI dùng xong bỏ.
5. Dữ liệu           Những gì được gửi cho nhà cung cấp model: <các loại>. Cấu hình lưu giữ: <…>.
                     Không có khóa bí mật trong prompt, log, commit.
6. Danh tính         Agent hoạt động dưới danh tính dịch vụ riêng, không bao giờ dùng tài khoản
                     của một người. Commit và bình luận được đánh dấu do agent tạo.
7. Kiểm toán         Mỗi lần chạy ghi lại: ai khởi động, agent + phiên bản, model, công cụ đã
                     dùng, chi phí, kết quả, liên kết tới bản ghi và artifact. Giữ <N> ngày.
8. Ngân sách         Mỗi lần chạy, mỗi người mỗi ngày, mỗi nhóm mỗi tháng.
9. Sự cố             Nút dừng khẩn: <cách làm>. Báo cáo tới: <đâu>. Họp rút kinh nghiệm trong <N> ngày.
10. Review           Chính sách này và danh mục agent được review mỗi <N> tháng.
```

## Một quy trình duyệt chạy được: nháp → duyệt → merge

Nền tảng mẫu ở [chương 19](19-build-a-minimal-platform.md) có một quy trình duyệt hoàn chỉnh, có test
([`code/tests/test_garage_exercises.py`](../code/tests/test_garage_exercises.py)):

| Bước | Ai | Hệ thống làm gì | Dấu vết trong sổ cái |
|---|---|---|---|
| 1. Gửi việc | Thành viên (`role: member`) | `POST /jobs`; tenant lấy từ token, không từ body | `job.queued`, `job.submitted_by {sub}` |
| 2. Agent làm | Agent `fixer` | Làm trên nhánh `garage/<job>` trong bản clone riêng | `workspace.prepared`, `tool.called`… |
| 3. Nháp | Hệ thống | Commit và push nhánh; job chuyển `needs_approval` | `workspace.saved {branch, commit}`, `approval.requested` |
| 4. Duyệt | Người khác, `role: approver` | `POST /jobs/{id}/approve`; người gửi tự duyệt bị từ chối (403) | `approval.granted {by}` |
| 5. Merge | Hệ thống | Merge nhánh vào `main`, trạng thái `merged`; duyệt lần hai trả 409 | `job.merged {commit}` |

Ba quy tắc được kiểm chứng bằng test chứ không bằng lời hứa: **không gì vào `main` khi chưa duyệt**, **người gửi không
tự duyệt** (bốn mắt), và **tenant khác không thấy job** (404). Sổ cái chỉ ghi thêm, nên câu hỏi "ai đã cho phép thay đổi
này?" luôn có câu trả lời: một dòng `approval.granted` với tên người, ngay trước `job.merged`.

Một lần chạy thật của quy trình này (agent sửa một lỗi, $0,073, dừng ở `needs_approval`) được ghi ở chương 19.

### Hai người duyệt, và lời xin duyệt có hạn

Hai luật thêm vào cùng quy trình (`Gateway(required_approvals=..., approval_ttl_s=...)` trong
[`garage/gateway.py`](../code/garage/gateway.py), test trong `ApprovalPolicyTest`):

| Luật | Cách làm | Kết quả HTTP | Vì sao |
|---|---|---|---|
| Agent rủi ro cần **hai** người duyệt | `required_approvals={"fixer": 2}`: lần duyệt đầu chỉ ghi `approval.granted`, trả `{"status": "needs_approval", "approvals": 1, "required": 2}`; lần thứ hai (người **khác**) mới merge | 200; cùng người duyệt hai lần: 409 | Một người có thể nhìn sót; hai người khác nhau khó sót cùng một chỗ. Người gửi job vẫn không được tính |
| Lời xin duyệt **hết hạn** | Mặc định 72 giờ tính từ `approval.requested`; quá hạn thì ghi `approval.expired`, trạng thái `expired`, **không merge** | 410 | Nhánh cũ được viết trên một `main` cũ; duyệt nó hôm nay là duyệt thứ không còn đúng. Chạy lại job thì rẻ hơn gỡ một merge sai |

Ví von: phiếu sửa xe cần chữ ký của cả tổ trưởng lẫn kiểm định viên khi đụng tới phanh; và một báo giá sửa chữa chỉ có
hiệu lực trong vài ngày, vì giá phụ tùng (và tình trạng xe) thay đổi.

Hai lựa chọn thiết kế cần cân nhắc cho hệ thống của bạn: số người duyệt nên gắn theo **agent** (như ở đây) hay theo
**mức rủi ro của thay đổi** (số file, thư mục nhạy cảm như `infra/`); và khi hết hạn, có nên tự chạy lại job (tốn tiền)
hay chỉ báo cho người gửi (ở đây chọn cách thứ hai).

## Dấu vết kiểm toán

Với mỗi lần chạy, bạn phải trả lời được: ai yêu cầu, agent nào (và phiên bản nào), model nào, nó có quyền làm gì, nó đã
làm gì (công cụ đã gọi, file đã đổi, lệnh đã chạy, các lần bị chặn), tốn bao nhiêu, tạo ra gì, và ai đã duyệt gì. Các
sự kiện ở chương 9 cộng với bản ghi đáp ứng điều này; hãy đặt cả hai dưới kiểm soát truy cập và có thời hạn lưu giữ.

## Dữ liệu và pháp lý

- **Cái gì rời khỏi tổ chức của bạn**: mọi thứ trong ngữ cảnh đều được gửi tới nhà cung cấp model. Hãy phân loại dữ
  liệu và quyết định cái gì được gửi. Kiểm tra các tùy chọn lưu giữ dữ liệu của nhà cung cấp; một số tính năng không đủ
  điều kiện zero data retention (Managed Agents có trạng thái và, tại thời điểm viết, không đủ điều kiện ZDR hay HIPAA:
  [overview](https://platform.claude.com/docs/en/managed-agents/overview)).
- **Điều khoản**: sản phẩm xây trên Agent SDK chịu Commercial Terms của Anthropic; bên thứ ba không được cung cấp đăng
  nhập claude.ai hay hạn mức của claude.ai khi chưa được chấp thuận; thương hiệu không được bắt chước Claude Code
  ([Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview)).
- **Công bố và ghi nguồn**: tuân theo quy định của tổ chức bạn về việc đánh dấu commit, bình luận và tin nhắn do AI
  tạo.

## Quản trị trên một nền tảng

Khi bạn phục vụ người khác (chương 18), quản trị trở thành một tính năng sản phẩm:

| Khách hàng cần | Nền tảng cung cấp |
|---|---|
| "Ai trong nhóm tôi đã chạy gì?" | Log kiểm toán theo tenant và chức năng xuất |
| "Agent của chúng tôi không bao giờ được push lên main" | Luật chính sách theo tenant, cưỡng chế trong hook và token |
| "Giới hạn chi tiêu của chúng tôi" | Ngân sách theo tenant (chương 10) |
| "Dữ liệu của chúng tôi ở vùng X / không bị lưu giữ" | Tùy chọn vùng và lưu giữ theo tenant, tài liệu trung thực về những gì mỗi harness giữ lại |
| "Duyệt trước khi gửi" | Quy trình duyệt trong giao diện |

Trong chiếc xe: đại lý lo đăng ký, giấy tờ bảo hiểm và thủ tục cho khách hàng, để họ chỉ việc lái.

## Lỗi thường gặp

- **Duyệt cho có.**
- **Agent dùng thông tin xác thực của một người**, khiến dấu vết kiểm toán đổ lỗi cho người vì hành động của agent.
- **Chính sách không có cưỡng chế.**
- **Không có người phụ trách** danh mục agent: định nghĩa trôi dạt mà không ai để ý.

## Cần viết
- Số người duyệt theo mức rủi ro của chính thay đổi (thư mục nhạy cảm, số dòng), thay vì theo loại agent.
