# 16. Dự án thực hành: ai-orchestration, dashboard agent tự làm

**Trạng thái:** Dàn ý · **Mục tiêu:** hiểu agent Claude thật sự hoạt động thế nào bằng cách tự xây táp-lô theo dõi
chúng.

> **Trong chiếc xe.** Cách nhanh nhất để hiểu một chiếc xe là tự làm bảng đồng hồ cho nó: bạn phải học mỗi cảm biến
> báo gì, khi nào máy chạy không tải, xăng đi đâu. Ở đây bạn làm táp-lô (và sau đó một bàn điều phối nhỏ) cho chính các
> agent Claude của bạn. Lab 1 bắt đầu từ [`code/hooks/observe.py`](../code/hooks/observe.py); Lab 11 là nền tảng ở
> [chương 19](19-build-a-minimal-platform.md).

## Vì sao làm dự án này
Đọc tài liệu giúp hiểu agent; tự xây màn hình theo dõi cho chúng giúp thấy chúng hành xử ra sao: khi nào một session
chờ bạn, subagent bắt đầu và kết thúc thế nào, token đi đâu, hook và bản ghi chứa gì, và việc giao đi mong manh đến mức
nào. **ai-orchestration** là một ứng dụng web Python nhỏ (chỉ thư viện chuẩn) cộng một PWA làm đúng những việc đó. Mỗi
giai đoạn dưới đây là một bài lab ứng với một chương của sách.

## Các bài lab

| Lab | Xây | Bạn học được (chương) |
|---|---|---|
| 1 | Một hook quan sát ghi `session id + agent id + sự kiện + thời gian` vào log cục bộ | Hook, sự kiện vòng đời, quan sát không tốn token (8) |
| 2 | Đọc bản ghi session → lượng token theo session và theo subagent | Vòng lặp agent và chi phí của nó (1, 10) |
| 3 | Một bộ chiếu → **Live Map**: các session với trạng thái (đang chạy / chờ bạn / rảnh) và subagent của chúng | Loại agent, fork hay mới, vòng đời subagent (3, 4) |
| 4 | Lịch sử + kho SQLite, có test | Session, lưu bền, độ tin cậy (11, 12) |
| 5 | Cảnh báo và trang System (sức khỏe máy chủ từ journald) | Quan sát, cái gì đáng cảnh báo (9) |
| 6 | Đưa lên mạng sau một identity proxy (JWT được kiểm tra ở origin), dưới dạng PWA cho điện thoại | Guardrail ở lớp môi trường (7) |
| 7 | So sánh với các màn hình chính thức: Agent view, `/usage`, Remote Control, OpenTelemetry | Claude đã cho sẵn những gì (9, 13) |
| 8 | Sửa agent lồng nhau: vẽ cha → con → cháu bằng `parent_agent_id` của OTel (hoặc `claude agents --json`), có test độ sâu 3 | Cây nhiều agent (4, 9) |
| 9 | Tab Admin: terminal web đầy đủ quyền, cộng cảnh báo → lối tắt tới log → sửa | Thiết kế bảo mật cho công cụ quyền lực (7, 15) |
| 10 | Plugin giao diện: cài/gỡ tab, sandbox trong iframe | Khả năng mở rộng và cô lập (6, 7) |
| 11 | Một **bộ chạy agent** trên Claude Agent SDK: khởi động, đặt ngân sách và dừng agent từ dashboard | Harness và bộ điều phối, SDK trong thực tế (2, 4, 10) |

## Nguyên tắc giữ trong lúc xây
- Dashboard quan sát; nó không chạy agent (cho tới Lab 11, dưới dạng một dịch vụ riêng).
- Mặc định chỉ đọc; thứ gì có hành động thì có tiến trình, xác thực, nút dừng khẩn và kiểm toán riêng.
- Commit nhỏ; mỗi lab kết thúc bằng test.
- Dùng agent để xây nó, và theo dõi chúng trên dashboard trong lúc làm: dự án quan sát chính quá trình xây dựng nó.

## Cần viết
- Code khởi đầu và test cho Lab 1-3.
- Ảnh chụp Live Map ở từng giai đoạn.
