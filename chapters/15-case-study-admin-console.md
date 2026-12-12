# 15. Tình huống thực tế: trang quản trị web do agent xây

**Trạng thái:** Dàn ý · **Mục tiêu:** một ví dụ từ đầu đến cuối dùng tới mọi chương.

> **Trong chiếc xe.** Táp-lô của chủ xe hiện đèn cảnh báo nhưng không có cách nào mở nắp capô. Chương này thêm một cửa
> bảo dưỡng có khóa: vào được toàn bộ khoang máy, nhưng chỉ chủ xe, có chuông báo động, sổ nhật ký và nút ngắt khẩn.
> Chương cũng cho thấy một sự cố trên thực tế: một chiếc xe được cử đi nhưng không bao giờ giao hàng về.

## Câu chuyện
Một dashboard theo dõi cá nhân (cây agent trực tiếp, lịch sử, sức khỏe máy chủ) chỉ hiện cảnh báo; muốn đọc log vẫn
phải SSH. Mục tiêu: một tab **Admin** có terminal web đầy đủ quyền trên máy chủ, dùng được từ máy tính và điện thoại.

## Các quyết định thiết kế (và chương mà mỗi quyết định minh họa)
- PTY cục bộ, không dùng SSH; các tab dựa trên tmux, sống sót khi mất kết nối (chương 13).
- Cùng origin với dashboard; terminal chạy như một tiến trình riêng; dashboard không bao giờ chạy lệnh (chương 7).
- Có guardrail ngay cả khi đầy đủ quyền: JWT của identity proxy trên HTTP + WebSocket, allowlist e-mail, kiểm tra
  Origin + CSRF, nút dừng khẩn tắt backend, kiểm toán session mà không ghi phím gõ (chương 7, 9).
- "Cảnh báo → lối tắt tới log → sửa": URL mang ID cảnh báo, không bao giờ mang lệnh (chương 7).
- Admin là plugin giao diện đầu tiên; sau này có kho plugin, plugin được sandbox trong iframe (chương 6).
- Giao việc: agent từ xa đầu tiên bị treo mà chưa push nên mất hết việc; lần chạy lại thực hiện cục bộ với bắt buộc push
  từng bước nhỏ (chương 4, 11).

## Cần viết
- Ảnh chụp màn hình, sơ đồ kiến trúc cuối cùng, và danh sách test.
