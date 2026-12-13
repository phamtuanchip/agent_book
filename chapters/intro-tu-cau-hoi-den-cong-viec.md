# Từ một câu hỏi đến một công việc

Đến cuối chương, bạn có thể nhìn vào một yêu cầu và quyết định nên dùng hội thoại, chương trình cố định hay vòng lặp agent. Bạn cũng sẽ chỉ ra được ai chịu trách nhiệm khi hệ thống chọn nhầm bước tiếp theo.

## Hai dòng lệch trong sổ giao hàng

Chiều thứ Sáu, Mai nhận được hai bảng kê hư cấu. Kho ghi ba kiện giấy. Bên nhận mới ký hai. Nếu Mai hỏi “Chênh bao nhiêu kiện?”, một chatbot có thể trả lời ngay từ hai con số trong câu hỏi. Nhưng trưởng nhóm lại nhắn “Tìm giúp vì sao lệch và soạn lời hỏi kho”. Để làm việc ấy, Mai phải tra mã phiếu, đọc ghi chú, rồi quyết định chứng từ nào còn thiếu. Có hôm hai chuyến dùng chung một phiếu. Có hôm kho đếm theo thùng còn bên nhận đếm theo kiện. Không thể biết trước tài liệu thứ hai cần mở chỉ bằng cách nhìn tên tệp thứ nhất.

Một workflow cố định rất hợp với phần tính chênh lệch. Chương trình ghép hai bảng theo mã phiếu, kiểm tra đơn vị rồi trả về các dòng chưa khớp. Người viết chương trình định sẵn các nhánh, kể cả nhánh báo lỗi. Một agent có thể nhận các dòng đã lọc, đọc danh mục chứng từ và chọn lần tra tiếp theo dựa trên kết quả vừa nhận. Điểm phân biệt nằm ở người quyết định thứ tự thao tác khi chạy. Cả ba cách đều có thể có giao diện chat. [Building effective agents](https://www.anthropic.com/research/building-effective-agents)

## Vì sao vòng lặp này trở nên thực dụng?

Năm 2022, công trình ReAct mô tả việc xen kẽ bước suy xét, hành động và quan sát. Một lần tra cứu có thể cung cấp bằng chứng cho lần chọn hành động kế tiếp. Đó là một mốc nghiên cứu cho agent dùng mô hình ngôn ngữ. Ý tưởng tác nhân trong khoa học máy tính đã có từ trước đó. [Bài báo ReAct](https://arxiv.org/abs/2210.03629)

Tháng 11 năm 2024, Anthropic giới thiệu Model Context Protocol (MCP). Khi hai ứng dụng cùng hiểu giao thức, tác giả một công cụ có thể tái sử dụng phần kết nối. Cùng với các API cho phép mô hình đề nghị gọi hàm bằng đối số có cấu trúc, điều đó làm giảm phần việc tích hợp cho mỗi thử nghiệm. Tốc độ làm nguyên mẫu tăng lên, còn chi phí kiểm thử và quyết định cấp quyền vẫn thuộc về nhóm triển khai. [Thông báo MCP](https://www.anthropic.com/news/model-context-protocol) · [Cách tool use hoạt động](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

Tháng 5 năm 2025, Anthropic công bố Claude Code đạt trạng thái phát hành chung (GA). Một lập trình viên có thể làm việc với agent ngay trong repo và quan sát thay đổi bằng các công cụ review quen thuộc. Cùng thông báo ấy, một số tích hợp vẫn mang nhãn beta. Cần đọc trạng thái theo đúng tính năng đang định dùng. [Thông báo Claude 4 và Claude Code](https://www.anthropic.com/news/claude-4)

## Đọc đường đi của một quyết định

```text
Mai → yêu cầu đối soát
       ↓
Workflow → dòng G07 lệch một kiện
       ↓
Agent → đề nghị đọc biên nhận G07
       ↓
Harness → kiểm tra quyền → đọc fixture
       ↓
Agent → lập bản nháp → Mai xem lại
```

Mũi tên là chiều chuyển dữ liệu. Harness là chương trình điều khiển phiên chạy. Chỉ harness được gọi hàm đọc. Dữ liệu mà hàm trả về có thể thay đổi lựa chọn kế tiếp của agent. Đường cuối dừng ở Mai vì nội dung gửi cho kho có thể ảnh hưởng đến người khác.

## Thử trên giấy

Cho hai dòng `G07,kien,3` và `G07,kien,2` theo thứ tự xuất, nhận. Lấy số xuất trừ số nhận. Output kiểm chứng là `G07,+1 kien`. Nếu thay đơn vị dòng thứ hai bằng `thung`, kết quả hợp lệ là `G07,can_xac_minh_don_vi`. Chưa có hệ số quy đổi thì phép trừ không còn ý nghĩa.

## Góc đào sâu

Nếu nhiệm vụ chỉ có phép trừ, thêm một vòng gọi mô hình sẽ tăng độ trễ mà không cung cấp bằng chứng mới. Nếu chứng từ nằm trong nhiều loại tài liệu, khả năng chọn một lần tra tiếp theo có thể đáng giá. Đo lợi ích bằng số trường hợp tìm đúng chứng từ trên cùng tập hồ sơ, đồng thời đếm cả số lần đọc và số lần phải nhờ người. Một câu trả lời xuôi tai không thay thế được mã chứng từ.

## Lỗi thường gặp

Một lỗi kín đáo là cho phép hệ thống kết luận “kho giao thiếu” khi nó mới thấy hai bảng khác nhau. Chênh lệch là điều đã đo. Nguyên nhân vẫn là giả thuyết. Bản nháp nên ghi “Hai bảng lệch một kiện ở G07. Nhờ kho xác nhận đơn vị và gửi biên nhận tương ứng.”

## Bài tập và gợi ý

Bạn có danh sách đồ mua ở nhà, hộp thư yêu cầu đổi lịch của một công ty hư cấu và bản sửa hàm tính tổng trong repo mẫu. Với mỗi việc, hãy chọn nơi thích hợp để dừng tự động hóa.

Gợi ý lời giải: cộng giá từ danh sách bằng chương trình cố định và hỏi người mua trước khi đặt hàng. Với lịch, cho đọc các khung giờ được chia sẻ rồi dừng ở thư nháp. Với hàm tính tổng, cho đọc diff và kết quả test offline rồi trả nhận xét kèm dòng liên quan. Người duyệt quyết định sửa hay hợp nhất. Ba ví dụ có điểm dừng khác nhau vì chi phí của một lựa chọn sai khác nhau.

## Tóm tắt

Bắt đầu từ quyết định cần đưa ra. Dùng phép tính xác định cho dữ kiện có cấu trúc. Cho agent chọn bước khi thông tin mới thật sự thay đổi cách làm tiếp. Giữ bằng chứng và điểm dừng rõ ràng để một người khác kiểm lại được.
