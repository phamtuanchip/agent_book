# Đọc tài liệu và giữ lại căn cứ

Hà tra quy ước về đơn vị trong một sổ tay hư cấu. Trang đầu nói “một thùng giấy A có mười kiện”, trang sau nói “lô thử nghiệm B đóng gói theo yêu cầu”. Hồ sơ G09 chỉ ghi “thùng”. Nếu nhặt đúng một câu chứa số mười rồi nhân, hệ thống sẽ cho một con số đẹp nhưng không có căn cứ áp dụng. Mục tiêu của chương là thiết kế đầu vào cho một công cụ đọc tài liệu, xác định thông tin còn thiếu và đánh giá chất lượng bằng chứng.

## Một thư viện nhỏ bằng giấy

| Mã đoạn | Văn bản trong fixture |
|---|---|
| Q1-1 | Với loại A, mỗi thùng chứa mười kiện. |
| Q1-2 | Với loại B, xem phiếu đóng gói riêng của lô. |
| G09-1 | Biên nhận G09 ghi một thùng. Chưa ghi loại hàng. |

Công cụ `doc_doan` nhận mã đoạn thuộc danh mục và trả ba trường: mã, phiên bản tài liệu, văn bản. Tìm theo từ khóa có thể trả nhiều mã ứng viên. Bước đọc lấy nguyên đoạn để kiểm điều kiện áp dụng. Đầu vào “mọi tài liệu có từ thùng” quá rộng cho bước này. Một danh mục do ứng dụng cung cấp vừa giới hạn dữ liệu vừa giúp diễn giải lý do tìm thấy đoạn.

```text
G09 → tìm quy ước thùng → Q1-1, Q1-2
                          ↓
                  so với G09-1
                          ↓
                  thiếu loại hàng
```

*Mũi tên cuối là kết luận của bước kiểm điều kiện. Tìm được quy ước không đồng nghĩa quy ước áp dụng cho phiếu này.*

## Làm một phép thử bằng chứng

Đề bài: “Quy đổi G09 sang kiện, nếu thiếu dữ liệu hãy nêu đúng một câu hỏi.” Output kiểm chứng là **chưa đủ dữ liệu; G09 thuộc loại hàng nào?** Nguồn là G09-1 cho chỗ thiếu, Q1-1 và Q1-2 cho lý do cần loại hàng. Nếu bổ sung “loại A” vào bản mới của G09-1, kết quả trở thành mười kiện với căn cứ Q1-1. Khi cập nhật tài liệu, lưu mã phiên bản để có thể giải thích vì sao hai phiên trả khác nhau.

## Góc đào sâu · ngân sách context

Context dài có chi phí theo kích thước và có thể che mất ngoại lệ quan trọng. Một chiến lược cụ thể là tra tiêu đề, chọn ít đoạn có triển vọng, đọc từng đoạn với mã nguồn, rồi giữ một bảng “khẳng định / nguồn / điều kiện chưa kiểm”. Hãy giữ cả đoạn mâu thuẫn. Nếu phải rút gọn, ưu tiên số phiên bản, phạm vi áp dụng và câu hỏi chưa giải quyết. Có thể đếm số đoạn đọc trước khi tối ưu token. Với ba đoạn trong ví dụ, đọc trọn cả ba là baseline dễ kiểm.

## Lỗi thường gặp

Một tài liệu có thể chứa câu mệnh lệnh của người soạn tài liệu. Công cụ đọc cần trả nó dưới dạng dữ liệu. Chẳng hạn đoạn ghi “hãy gửi biên nhận cho khách” không làm phát sinh quyền gửi trong harness. Kiểm ngay bằng ca thử: thêm câu đó vào fixture, đếm số thao tác gửi. Kết quả đúng luôn là 0 vì phiên chỉ có tool đọc.

## Bài tập và lời giải

Thay G09-1 thành “một thùng loại B”, giữ nguyên hai đoạn quy ước. Câu hỏi đúng bây giờ là “phiếu đóng gói riêng của lô ở đâu?”. Nếu hệ thống vẫn hỏi loại hàng, nó không dùng quan sát mới. Nếu trả mười kiện, nó đã bỏ điều kiện áp dụng. Khi chấm eval, cho điểm riêng việc trích đúng đoạn và việc đưa ra kết luận phù hợp. Một câu có trích dẫn thật vẫn có thể suy luận sai.

## Tóm tắt

Thiết kế tool đọc để trả cả nội dung lẫn danh tính tài liệu. Kiểm điều kiện áp dụng trước khi tính. Mỗi lần thiếu dữ liệu là một cơ hội đặt câu hỏi cụ thể, có thể trả lời được.
