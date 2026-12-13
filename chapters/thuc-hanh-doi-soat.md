# Một phiên đối soát có điểm dừng

Mai muốn chạy lại hồ sơ G07 sau mỗi lần sửa phần mềm. Nếu mỗi lần thử đều gọi dịch vụ trực tuyến, khi output thay đổi cô sẽ khó biết lỗi nằm ở model, công cụ hay dữ liệu. Trong chương này bạn sẽ thay model bằng một fixture quyết định bước kế tiếp, quan sát kết quả, rồi thử hai tình huống khiến harness phải dừng sớm.

## Chạy từ checkout

Tại thư mục gốc, chạy `python examples/doi_soat.py`. Cần Python 3.9 trở lên. Toàn bộ dữ liệu nằm trong tệp ví dụ. Kết quả:

```text
G07 +1
G08 +0
G09 can_xac_minh_don_vi
cho_duyet | G07 | Bien nhan ghi 2 kien. Chua co phieu bo sung.
```

Dòng đầu cho biết còn thiếu một kiện nếu hai bảng dùng cùng đơn vị. Dòng cuối ghi nội dung đọc được trên biên nhận. Hai điều này chưa chứng minh bên nào làm thất lạc kiện hàng.

## High-Level Architecture

![Đường đi qua harness và các ranh giới quyền](../assets/architecture.svg)

*Hình 1. Mũi tên liền nối các bước thực thi. Chỉ lớp công cụ mở dữ liệu. Với fixture, dữ liệu là một bảng tra cục bộ. Khi triển khai từ xa, dịch vụ đích kiểm tra danh tính riêng.*

## Từ lời đề nghị tới quan sát

1. Hàm `chay` chuyển lịch sử quan sát cho `fixture`. Lượt đầu lịch sử rỗng.
2. Fixture trả về đối tượng `{"tool":"doc_phieu","phieu":"G07"}`. Đây là yêu cầu có cấu trúc, chưa có thao tác đọc nào xảy ra.
3. Harness so khớp chính xác tên công cụ, trường, giá trị và tập phiếu cho phép. Một trường thừa cũng làm đề nghị bị từ chối.
4. Lớp đọc trả ghi chú hư cấu. Harness ghi cặp mã phiếu và kết quả vào lịch sử. Fixture nhìn thấy một quan sát nên đề nghị kết thúc.
5. Harness trả trạng thái chờ duyệt. Người duyệt thấy cả mã phiếu và nội dung nguồn để quyết định có cần hỏi kho.

Ví dụ giữ lịch sử trong RAM để có thể kiểm tra từng bước. Khi chạy thành dịch vụ, hãy lưu phiên có mã riêng, thứ tự sự kiện, phiên bản chính sách và trạng thái trước/sau. Nếu crash sau thao tác bên ngoài nhưng trước khi ghi kết quả, đọc lại trạng thái dịch vụ đích bằng mã yêu cầu trước khi thử lần nữa. Với thao tác không tra được kết quả, chuyển người xử lý.

## Góc đào sâu · giới hạn thật nằm ở đâu?

Policy gate quyết định yêu cầu cụ thể có được thực hiện. Sandbox giới hạn tài nguyên tiến trình có thể chạm tới dù code xử lý có lỗi. MCP quy định cách client tìm và gọi tool do server mô tả. Một remote MCP server có thể dùng tài khoản riêng để gọi dịch vụ đích. Phải xét cả quyền ở server và quyền do dịch vụ đích cấp cho tài khoản đó. Fixture trong bài chỉ có dữ liệu trong bộ nhớ. Nó không triển khai sandbox hệ điều hành hay MCP server. [Kiến trúc MCP](https://modelcontextprotocol.io/docs/learn/architecture)

Giới hạn ba lượt giữ phiên ngắn ngay cả khi bên đề xuất bước quên dừng. Giới hạn này không xử lý được một tool bị treo ở lượt thứ nhất. Muốn chạy qua mạng cần deadline riêng cho từng lần gọi, cùng deadline toàn phiên. Chỉ thử lại lỗi tạm thời trong thời gian còn lại.

## Lỗi thường gặp

Dùng mã phiếu làm khóa rồi ghi đè dòng trùng sẽ biến hồ sơ lỗi thành kết quả tưởng như hợp lệ. Ví dụ chủ động báo lỗi khi trùng mã vì hợp đồng đầu vào yêu cầu mỗi bảng đã tổng hợp. Nếu hệ thống nguồn ghi mỗi chuyến một dòng, phải đổi hợp đồng và gom theo mã phiếu cùng đơn vị trước khi so sánh.

## Bài tập và lời giải

Thay tập `{"G07"}` trong lời gọi bằng `set()`. Điểm dừng đúng là `tu_choi` với danh sách quan sát rỗng. Kiểm tra trực tiếp giá trị trả về của hàm. Phần in minh họa ở cuối script dành cho ca thành công có một quan sát.

Viết fixture luôn trả cùng đề nghị đọc. Với giới hạn hai lượt, phải nhận `het_ngan_sach` và đúng hai sự kiện. Nếu chỉ kiểm tra số sự kiện, một triển khai gắn nhầm trạng thái “đã xong” vẫn vượt test. Chạy `python -B -m unittest discover -s examples` để xem năm phép thử gồm cả từ chối sai schema.

## Tóm tắt

Tách phép tính xác định khỏi quyết định chọn tài liệu. Lưu quan sát làm bằng chứng, gắn ngân sách cho vòng lặp và để người duyệt quyết định hành động có tác động bên ngoài.
