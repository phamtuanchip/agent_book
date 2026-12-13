# Viết hợp đồng giữa model và kho chứng từ

Sáng thứ Hai, kho gửi thêm biên nhận. Mai muốn thay bộ đọc fixture bằng một dịch vụ nội bộ hư cấu nhưng giữ nguyên bài test nghiệp vụ. Đây là lúc một tên hàm tưởng như rõ ràng, `read`, bộc lộ điểm yếu. Đọc cái gì, ai được đọc, lỗi nào được thử lại, và kết quả lớn nhất bao nhiêu? Cuối chương bạn sẽ thiết kế được một hợp đồng trả lời bốn câu hỏi này trước khi chạm tới mạng.

## Từ một động từ đến một schema

Tool chỉ cần một mã phiếu. Nếu tool nhận một chuỗi chỉ dẫn tự do, chương trình sẽ phải diễn giải ý định lần thứ hai. Schema sau mô tả tài liệu đầu vào của bài tập:

```json
{
  "type": "object",
  "properties": {
    "phieu": {"type": "string", "pattern": "^G[0-9]{2}$"}
  },
  "required": ["phieu"],
  "additionalProperties": false
}
```

Schema kiểm hình dạng. Mã `G99` đúng hình dạng dù người dùng chỉ được đọc G07. Policy gate phải kiểm danh tính phiên, phạm vi phiếu và hành động. Hàm mẫu ở chương trước giải quyết miền hẹp hơn bằng cách so sánh toàn bộ đề nghị với một đối tượng mong đợi rồi kiểm tập quyền. Khi đổi sang validator JSON Schema, giữ cả hai phép kiểm. [Định nghĩa tool trong Messages API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

## Lần theo một lỗi

```text
Đề nghị G99 → đúng schema → ngoài phạm vi phiên
                                   ↓
                              từ chối quyền
                                   ↓
                          số lần gọi đích = 0
```

*Chiều ngang là các phép kiểm. Nhánh dọc kết thúc trước adapter. Số lần gọi đích là bằng chứng có thể đo bằng bộ đếm trong test.*

Input `{"phieu":"G07","format":"tat_ca"}` bị loại ở schema. Input `{"phieu":"G99"}` bị loại ở gate. Nếu G07 hợp lệ nhưng dịch vụ đọc hết thời gian chờ, trả lỗi tạm thời với mã yêu cầu. Đừng trả một chuỗi rỗng cho cả ba: model sẽ dễ diễn giải thành “không có phiếu”. Output thành công cần mã phiếu, mã phiên bản và nội dung có giới hạn. Kết quả quá dài phải có cờ cắt ngắn hoặc con trỏ phân trang để người đọc biết còn phần chưa thấy.

## Từ fixture sang triển khai

Chạy harness trong tiến trình cục bộ là đường ngắn nhất để debug một hồ sơ. Điểm yếu là tài nguyên và quyền của tiến trình có thể gắn với tài khoản người dùng. Chạy worker riêng theo phiên giúp đặt trần CPU, bộ nhớ, thời gian và thư mục. Đổi lại, phải quản lý hàng đợi, thu dọn phiên bị hủy và gắn sự kiện về đúng hồ sơ. Một dịch vụ quản lý chuyển một phần việc vận hành runtime cho nhà cung cấp nhưng nhóm vẫn phải chịu trách nhiệm nguồn dữ liệu, chính sách, chi phí và người duyệt.

MCP phù hợp khi nhiều ứng dụng cần cùng danh mục tool của kho. Trong mô hình này, client gọi server theo hợp đồng giao thức. Server gọi dịch vụ đích với danh tính thực thi được cấp. Giao thức không tự trao cho client quyền filesystem của server, và một sandbox cục bộ không tự thu hẹp quyền của remote server. Nếu nhu cầu chỉ là gọi một hàm cùng tiến trình, một adapter bình thường dễ kiểm hơn. [Kiến trúc MCP](https://modelcontextprotocol.io/docs/learn/architecture)

## Góc đào sâu · thời gian chờ không cho biết kết quả

Giả sử deadline mỗi lần đọc là hai giây và cả phiên chỉ còn ba giây. Lần đầu hết hai giây, lần thứ hai phải dùng phần thời gian còn lại hoặc chuyển người. Đừng khởi tạo lại ngân sách toàn phiên sau mỗi lần thử. Với đọc dữ liệu thay đổi, thử lại có thể thấy phiên bản mới. Lưu mã phiên bản quan sát được để không vô tình ghép hai nửa của hai lần cập nhật.

## Lỗi thường gặp, bài tập và lời giải

Một adapter gặp lỗi dịch vụ rồi trả “không tìm thấy chứng từ”. Người duyệt sẽ yêu cầu kho bổ sung một tài liệu vốn đã có. Cho ba ca: dịch vụ trả kết quả thiếu phiếu hợp lệ, kết nối quá hạn và gate từ chối. Đáp án mong đợi lần lượt là `thieu_chung_tu`, `loi_tam_thoi`, `tu_choi`. Chỉ ca giữa có thể đáng thử lại trong cùng phiên. Thêm bộ đếm vào adapter giả rồi thử ca từ chối; kỳ vọng là 0. Nếu bộ đếm bằng 1 dù kết quả trả về đã che dữ liệu, chính sách đã được áp dụng quá muộn.

## Tóm tắt

Tool là một hợp đồng về dữ liệu, quyền, lỗi và giới hạn tài nguyên. Viết các ca từ chối ngay bên cạnh ca thành công. Khi chuyển từ fixture sang mạng, giữ hợp đồng quan sát được và thêm cơ chế xử lý timeout, phiên bản cùng ngân sách.
