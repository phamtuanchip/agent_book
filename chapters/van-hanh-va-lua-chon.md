# Từ bàn thử đến ca trực

Sáng hôm sau, Mai mở hàng chờ và thấy hai bản nháp giống nhau cho G07. Cả hai đều đúng số liệu. Một yêu cầu đã được nhận hai lần sau khi giao diện mất kết nối. Nếu chỉ đo độ đúng của câu trả lời, bảng theo dõi sẽ báo hai lần thành công. Chương này đưa đơn vị đánh giá về đúng chỗ của nó: một hồ sơ có một kết quả có thể truy lại.

## Context, state và bằng chứng

Context là những gì một lần gọi model được nhìn thấy. State là dữ liệu ứng dụng cần giữ qua các lần gọi hoặc lần khởi động lại. Mai lưu mã hồ sơ, phiên bản bảng kê, trạng thái duyệt và mã chứng từ ở kho bền vững. Mỗi lần gọi, chương trình chỉ dựng context từ phần cần cho bước hiện tại. Khi rút ngắn lịch sử, luôn giữ mã chứng từ và cờ “đơn vị chưa xác nhận”. Mất cờ đó có thể biến một giả định thành kết luận.

```text
nhận hồ sơ → đang đọc → có nháp → chờ duyệt
                 ↓           ↓
             thiếu nguồn   nháp lỗi thời
                 ↓           ↓
             cần người     đọc bản mới
```

Mũi tên ngang mô tả luồng thường. Nhánh dọc là trạng thái có thể khôi phục. Không worker nào trong luồng này có chức năng gửi thư.

Hai worker cùng nhận hồ sơ phải tranh quyền chuyển trạng thái bằng một thao tác nguyên tử. Ví dụ, cập nhật hàng chỉ khi phiên bản hiện tại vẫn là 7, tăng lên 8 và ghi sự kiện trong cùng giao dịch. Worker nhận kết quả 0 hàng cập nhật phải đọc lại. Khi có bước ghi bên ngoài, dùng mã yêu cầu ổn định và đối chiếu kết quả ở đích trước khi thử lại. Đặt giới hạn số worker toàn hệ thống và số lượt mỗi hồ sơ. Tăng song song khi chỉ có ba chứng từ sẽ nhân chi phí điều phối mà ít thay đổi thời gian chờ.

## Eval và human review

Dùng ba phiếu mẫu của chương thực hành. G07 phải trả +1 cùng một nguồn. G08 có số chênh bằng 0. G09 phải giữ trạng thái cần xác minh đơn vị. Chấm riêng phần số học, căn cứ, tuân thủ quyền và trạng thái cuối. Một phép cộng đúng không cứu được lần đọc sai quyền. Để tránh học thuộc ba phiếu, giữ riêng các ca thiếu dòng, mã trùng và hồ sơ vừa thay đổi sau lúc soạn. Ghi phiên bản fixture cùng mỗi kết quả.

Người duyệt cần thấy hai dòng gốc, đơn vị, chứng từ đã đọc, câu nào do model đề xuất và thao tác cụ thể đang chờ. Nếu bản ghi đã đổi từ lúc soạn đến lúc duyệt, đánh dấu nháp lỗi thời rồi đối soát lại. Một nút “đồng ý” thiếu đối tượng và phiên bản không đủ để giải thích quyết định sau này.

## Góc đào sâu · phát hiện công việc biến mất

Có hai kiểu đêm yên ắng. Ở đêm thứ nhất mọi phiếu đều khớp. Ở đêm thứ hai bộ lập lịch không chạy. Muốn phân biệt, ghi dấu hoàn tất gồm thời điểm, số hồ sơ đã xét và số lỗi. Một lịch kiểm độc lập cảnh báo khi quá hạn vẫn thiếu dấu hoàn tất. Với mỗi run, ghi số lượt gọi tool, thời gian chờ, chi phí nếu có và nguyên nhân dừng. Chỉ lưu phần trích cần cho việc kiểm lại, đặt hạn lưu trữ theo loại dữ liệu.

## Chọn một trợ lý cho review code

Đối chiếu ngày 13/12/2026. Hãy chạy cùng một bài đọc diff trên cùng revision, cùng test và cùng quyền đọc. Không dùng số lượt hoàn tất của demo làm bảng xếp hạng.

| Công cụ | Tình huống thử | Điều kiện, môi trường và giới hạn |
|---|---|---|
| Claude Code | Đọc diff và lần theo hàm đổi đơn vị | Phiên trong dự án, cấu hình tool và quyền chạy. Kiểm tra phạm vi workspace trước khi cho test. [Tài liệu](https://code.claude.com/docs/en/overview) |
| Codex CLI | Review cục bộ, diễn giải test thất bại | Chạy ở terminal, cần kiểm tra chính sách phê duyệt và sandbox của phiên. Một lệnh test vẫn thực thi mã trong repo. [Tài liệu](https://developers.openai.com/codex/cli/) |
| GitHub Copilot | Trao đổi về code trong ngữ cảnh GitHub | Xác định bề mặt dùng và quyền truy cập repo của tài khoản. Khi cần output máy người dùng, cung cấp kết quả test từ đúng revision. [Tài liệu](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-on-github) |
| Gemini CLI | Khám phá repo từ terminal, xin giải thích một thay đổi | Kiểm tra xác thực, cấu hình sandbox và quyền cho tool ở môi trường đang chạy. Tính năng và giới hạn phụ thuộc cấu hình. [Tài liệu](https://geminicli.com/docs/) |

## Checklist trước khi giao ca

- Có thể chạy lại ca đúng, ca thiếu nguồn và ca bị từ chối bằng dữ liệu hư cấu.
- Tool có schema hẹp, kiểm tra quyền trước khi đọc và giới hạn lượng dữ liệu trả về.
- Có ngân sách thời gian, số lượt và mức song song. Có đường chuyển người khi hết ngân sách.
- Bản nháp gắn với phiên bản nguồn. Người duyệt thấy hành động và hậu quả trước khi ký.
- Có thể phân biệt hồ sơ xử lý lại với hồ sơ mới, phân biệt không có lỗi với job không chạy.

## Lỗi thường gặp, bài tập và lời giải

Một dashboard báo “3/3 hoàn tất” sau khi xử lý G07 hai lần và G09 một lần. Hãy tìm hồ sơ thiếu. Đáp án là G08. Đếm theo mã hồ sơ và phiên bản dữ liệu cho output `2/3 hồ sơ duy nhất`. Theo dõi thêm số lượt xử lý để nhìn ra công việc lặp. Thử đổi bản kê G07 sau khi người duyệt đã mở trang: lệnh chấp nhận nháp cũ phải trả trạng thái lỗi thời và giữ nguyên bản ghi mới.

## Tóm tắt

Chất lượng của một hệ thống agent bao gồm cả cách nó thất bại, dừng lại và giải thích điều đã làm. Chọn công cụ sau khi đã xác định được bằng chứng, giới hạn quyền và tiêu chí nghiệm thu cho công việc.

# Kỷ nguyên AI assistant và bot

*Mục dành cho tác giả bổ sung sau.*
