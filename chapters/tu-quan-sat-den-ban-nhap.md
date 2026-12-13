# Một bản nháp sống qua hai phiên làm việc

Khi Mai thử hệ thống với một người, một cửa sổ chat có vẻ đã đủ. Tình huống đổi khác khi Hà mở cùng hồ sơ trước giờ nghỉ. Mai đang sửa “kiện” thành “thùng”, còn Hà đọc bản cũ và bấm duyệt. Nếu hệ thống giữ một trường boolean `approved`, ngày mai hai người sẽ khó trả lời câu hỏi đơn giản: Hà đã đọc câu nào?

Mục tiêu của chương là viết một hợp đồng cập nhật có thể kiểm chứng sau khi mất kết nối, nhận diện nháp lỗi thời và phân biệt duyệt nội bộ với gửi đến người nhận.

## Gắn quyết định với một phiên bản

Một hồ sơ gồm mã phiếu, số phiên bản, trạng thái và nội dung. Ở lần tạo, phiên bản bằng 1. Cả sửa lẫn duyệt đều phải gửi kèm số phiên bản mà người dùng đã thấy. Database cập nhật có điều kiện trong một câu lệnh. Khi hai người cùng gửi phiên bản 1, chỉ lần cập nhật đầu tiên tìm thấy hàng còn khớp. Cách kiểm “đọc trước, nếu bằng thì ghi sau” có một khe thời gian để cả hai cùng vượt qua.

```text
Mai          Kho bản nháp               Hà
 |                |                      |
 | mở bản 1       |        mở bản 1      |
 | sửa bản 1    → |                      |
 |             bản 2                     |
 |                | ← yêu cầu duyệt v1   |
 |                | → từ chối            |
 |                | ← đọc lại và duyệt v2|
 |             bản 3 đã duyệt            |
```

*Đọc từ trên xuống. Hai mũi tên duyệt đều mang số phiên bản mà người đọc đã nhìn thấy. Chỉ mũi tên cuối khớp dữ liệu hiện hành.*

## Một giao dịch cho trạng thái và lịch sử

Chạy `python examples/ban_nhap.py` tại thư mục gốc. SQLite đã có trong thư viện chuẩn của Python. Ví dụ mở database trong bộ nhớ và chỉ lưu nháp.

```text
da_tao
da_ton_tai
cho_duyet
tu_choi_phien_ban_hoac_trang_thai
da_duyet
audit 3
```

Hai lần tạo cùng mã mô phỏng việc giao diện không nhận được phản hồi rồi thử lại. Khóa chính bảo đảm một hồ sơ. Khi hai nội dung tạo khác nhau trùng mã, kết quả “đã tồn tại” cũng yêu cầu người gọi tải lại nội dung. Nó không xác nhận chính văn bản mới đã được ghi. Câu lệnh sửa chỉ thành công khi mã, phiên bản và trạng thái cùng khớp. Sau đó sự kiện được ghi trong cùng giao dịch. Nếu ghi sự kiện hỏng, database hoàn tác cả thay đổi. Sau lệnh duyệt, sổ có ba sự kiện: tạo, sửa, duyệt.

## Góc đào sâu · những gì cần nhớ và những gì nên quên

Phiên bản workflow, mã nguồn chứng từ và trạng thái duyệt có giá trị lâu hơn context gửi cho model. Khi khôi phục công việc buổi sáng, dựng context mới từ dữ liệu đã xác minh, kèm câu hỏi đang bỏ ngỏ. Bản tóm tắt “G07 giao thiếu” làm mất điều kiện “nếu hai bảng dùng cùng đơn vị”. Một bản ghi có cấu trúc giữ được điều kiện ấy ngay cả khi cần rút ngắn hội thoại.

SQLite trong bài giúp cô lập quy tắc phiên bản với vấn đề phân tán. Trên một máy, nó còn có thể giữ dữ liệu sau khi ứng dụng đóng bằng cách dùng đường dẫn tệp. Khi nhiều tiến trình cùng ghi, hãy xử lý trường hợp database bận, giữ giao dịch ngắn và theo dõi thời gian chờ khóa. Mã mẫu không có xác thực người dùng. Trong ứng dụng thật, cả người sửa lẫn người duyệt phải được kiểm quyền trước thao tác, và sự kiện thành công cần ghi danh tính đã xác thực.

## Lỗi thường gặp

Nhầm “đã duyệt” với “đã gửi” sẽ tạo lời hứa mà hệ thống chưa thực hiện. Nếu dashboard ghi “đã gửi” ngay sau lệnh duyệt ở trên, báo cáo sẽ sai với mọi hồ sơ: chương trình không có bộ gửi. Lỗi thứ hai là ghi toàn bộ nội dung tài liệu vào audit dù chỉ cần mã chứng từ. Quyết định trường nào cần giữ ngay khi thiết kế đường ghi dữ liệu.

## Bài tập và lời giải

Thêm một lần duyệt phiên bản 3 sau khi G07 đã duyệt. Dự đoán số sự kiện trước khi chạy. Đáp án vẫn là ba. Điều kiện trạng thái chặn lần duyệt tiếp theo dù số phiên bản khớp. Đổi kết nối sang một tệp thử trong thư mục tạm, đóng rồi mở lại và đọc sự kiện theo thứ tự id. Kết quả mong đợi cho cột phiên bản là `1, 2, 3`. Cách thử này phát hiện một lỗi mà unit test một phiên trong bộ nhớ thường bỏ sót: ứng dụng quên commit trước khi kết thúc.

## Tóm tắt

Kiểm tra phiên bản và trạng thái ngay tại nơi ghi. Gắn sự kiện với cùng giao dịch. Khi trả kết quả cho người duyệt, ghi đúng tác động mà hệ thống đã thực hiện.
