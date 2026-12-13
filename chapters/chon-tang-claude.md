# Chọn tầng Claude cho một công việc

Mai đã có chương trình so khớp phiếu. Đồng nghiệp của cô muốn nhúng nó vào bàn tiếp nhận yêu cầu để nhân viên nhấn một nút và nhận bản nháp. Một người khác chỉ cần trợ lý đọc code khi ngồi ở terminal. Hai người có thể chọn cùng một model nhưng cần hai cách vận hành khác nhau. Cuối chương, bạn sẽ biết thành phần nào giữ vòng lặp, ai thực thi tool và ai lưu bằng chứng.

## Bốn cửa vào

Với **Claude Code**, người phát triển làm việc trực tiếp trong dự án. Công cụ đọc tệp, đề nghị sửa và chạy lệnh theo cấu hình phiên. Với bài review phép tính, có thể yêu cầu “đọc diff, tìm trường hợp đơn vị khác nhau và nêu test cần có”. Người sở hữu checkout cần biết thư mục làm việc, chế độ quyền và bước nào phải chờ duyệt. [Claude Code](https://code.claude.com/docs/en/overview)

Với **Claude Agent SDK**, chương trình Python hoặc TypeScript có thể dùng vòng lặp và bộ công cụ của Claude Code. Nhóm của Mai chịu trách nhiệm cấp workspace, danh tính, deadline và cách trình kết quả cho người dùng. Khi đã có runtime, lý do viết code tích hợp là để gắn nhiệm vụ với hồ sơ nghiệp vụ và giao diện hiện có. [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview)

Với **Messages API**, ứng dụng mô tả các tool bằng tên, ý nghĩa và input schema. Khi model đề nghị một client tool, chương trình kiểm tra yêu cầu, thực thi rồi trả tool result gắn với mã lần gọi tương ứng. Nhóm tự quyết định điều kiện dừng, phần lịch sử gửi lại và cách thu hồi quyền. Đây là cách thuận tiện để giữ hợp đồng rất hẹp như chỉ đọc một biên nhận theo mã. [Tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

Với **Managed Agents**, phiên, môi trường và agent là tài nguyên được quản lý qua API. Phiên lưu trạng thái qua các lần tạm dừng. Tài liệu ngày 13/12/2026 ghi **Beta** và yêu cầu beta header. Đừng lấy trạng thái phát hành chung (GA) của một sản phẩm làm cam kết cho từng tính năng con. Trước khi chọn dịch vụ, hãy xét yêu cầu lưu trữ hồ sơ, quyền xóa phiên và cách lấy lại kết quả sau mất kết nối. Các bài thực hành trong sách chạy cục bộ. [Managed Agents, Availability và Data handling](https://platform.claude.com/docs/en/managed-agents/overview)

## Một lượt gọi có hai chiều

```text
Ứng dụng → model       mô tả công cụ và câu hỏi
Model → ứng dụng       đề nghị đọc phiếu G07
Ứng dụng → kho mẫu     kiểm quyền rồi đọc
Kho mẫu → ứng dụng     biên nhận ghi hai kiện
Ứng dụng → model       kết quả gắn với lần gọi
Model → người duyệt    bản nháp có dẫn chứng
```

Các mũi tên là chiều chuyển thông điệp. Hai dòng giữa xảy ra ở phía ứng dụng khi dùng client tool. Nếu quyền bị từ chối, không có lần đọc kho mẫu.

## Skill, hook và subagent

Một **skill** đóng gói chỉ dẫn chuyên môn có thể nạp khi cần. Skill đối soát có thể giải thích cách phân biệt số thùng với số kiện. Một **hook** chạy tại sự kiện vòng đời đã cấu hình. Hook trước khi gọi tool có thể tham gia kiểm soát thao tác. Vì hook có thể chạy lệnh, người vận hành phải đọc mã hook và xem quyền của tiến trình. Một **subagent** có thể làm nhiệm vụ hẹp trong ngữ cảnh riêng, chẳng hạn tìm đoạn tài liệu giải thích đơn vị. Hãy yêu cầu nó trả mã tài liệu và trích đoạn để phiên chính đối chiếu. [Skills](https://code.claude.com/docs/en/skills) · [Hooks](https://code.claude.com/docs/en/hooks) · [Subagents](https://code.claude.com/docs/en/sub-agents)

## Góc đào sâu và lỗi thường gặp

Đóng gói hướng dẫn đọc phiếu thành skill không làm bộ đọc có thêm quyền. Ngược lại, nếu một tool có quyền ghi và ta chỉ dặn “hãy đọc”, một lựa chọn nhầm vẫn có thể gây hậu quả. Hãy cấp cho phiên một bộ đọc thực sự chỉ đọc. Tương tự, tách subagent giúp thu gọn context, nhưng thêm chi phí truyền kết quả, tổng hợp và giải quyết bất đồng.

## Bài tập có đáp án

Vẽ đường đi cho yêu cầu “tra G07” khi dùng Messages API. Output mong đợi khi quyền rỗng là **0 lần đọc kho**, cùng một sự kiện từ chối có mã hồ sơ. Khi chuyển sang SDK, thay thành phần giữ vòng lặp bằng runtime của SDK và giữ nguyên kỳ vọng kiểm thử. Khi chuyển sang dịch vụ quản lý, bổ sung câu hỏi “lịch sử phiên được lưu ở đâu và khi nào xóa?”. Bài tập này kiểm tra ranh giới trách nhiệm mà không cần đăng ký dịch vụ.

## Tóm tắt

Chọn giao diện từ người dùng thực tế, vị trí dữ liệu và nơi đặt quyền thực thi. So sánh chi phí vận hành ở cùng một nhiệm vụ trước khi quyết định tự giữ vòng lặp hay dùng runtime có sẵn.
