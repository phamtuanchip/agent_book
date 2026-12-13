# Ai giữ chìa khóa của phiên G07?

Mai có thể dùng một công cụ ở terminal để xem lại phép trừ. Hà lại cần một nút trong ứng dụng kho để mỗi nhân viên chỉ thấy phiếu của mình. Cả hai cùng gọi việc đó là “dùng Claude”, nhưng lỗi ở terminal ảnh hưởng đến một checkout, còn lỗi trong ứng dụng kho có thể làm hai người đọc nhầm hồ sơ của nhau. Đọc xong chương này, bạn sẽ phân được người giữ vòng lặp, người cấp quyền và nơi giữ bằng chứng cho từng phương án.

![Bốn lựa chọn runtime cho cùng nhiệm vụ](../assets/g07-he-sinh-thai.svg)

*Hình 2. Đọc từng hàng như một phương án cho G07. Bốn hàng cùng trả lời câu hỏi ai giữ vòng lặp, không phải bốn bước bắt buộc nối tiếp nhau.*

## Một nhiệm vụ, bốn chỗ đặt vòng lặp

**Messages API.** Ứng dụng gửi messages và định nghĩa tool. Với client tool, ứng dụng nhận đề nghị, xác thực tham số, chạy hàm rồi gửi kết quả cho lượt tiếp theo. Nhóm tự chọn lịch sử nào được đưa lại vào context, lưu hồ sơ ở đâu và phiên sẽ dừng sau bao nhiêu lượt. Cách này hợp với bàn đối soát đã có sẵn kho dữ liệu, chính sách và giao diện. Phải tự xử lý lỗi ghép kết quả sai lần gọi và trường hợp UI gửi lại yêu cầu. [Messages API](https://platform.claude.com/docs/en/api/overview) · [Tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)

**Claude Agent SDK.** Nhóm nhúng runtime có sẵn vào dịch vụ Python hoặc TypeScript. Runtime lo chu trình gọi model và công cụ, hỗ trợ tiếp tục session. Ứng dụng vẫn gắn session với đúng người, đúng workspace và đúng bộ tool. Nếu hai nhân viên có quyền khác nhau, việc giữ được mã session chưa chứng minh người đang mở nó được xem dữ liệu cũ. Chọn SDK khi cần workflow tích hợp sâu nhưng muốn dùng lại khả năng đọc tệp và điều phối phiên. [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview)

**Managed Agents.** Khi ca trực có thể dừng nhiều giờ rồi tiếp tục, nhóm có thể chọn API quản lý agent, môi trường và session. Dịch vụ giữ trạng thái phiên; nhóm quyết định dữ liệu nào đưa lên, cách nhận sự kiện và danh tính nào được gọi hệ thống kho. Kiểm tra quy tắc lưu và xóa phiên trước khi chọn. Tài liệu đối chiếu ngày 13/12/2026 ghi Beta. Bài tập G07 dùng dữ liệu tại chỗ và không cần tạo tài nguyên dịch vụ. [Managed Agents, trạng thái và lưu dữ liệu](https://platform.claude.com/docs/en/managed-agents/overview)

**Claude Code.** Khi Mai ngồi tại terminal để đọc diff và chạy test, sản phẩm đã có giao diện, vòng lặp, tool và phiên làm việc. Cô chọn thư mục, xem đề nghị thao tác và kiểm soát các quyền trong cấu hình. Lịch sử phiên trợ lý phục vụ công việc phát triển; sổ duyệt nghiệp vụ vẫn cần mã phiếu và phiên bản riêng. Cách này hợp với công việc có người trực tiếp xem kết quả. [Claude Code](https://code.claude.com/docs/en/overview)

## Năm chi tiết thường bị đặt nhầm chỗ

Trong repo mẫu, **CLAUDE.md** có thể ghi quy ước “chạy test offline trước khi nhận xét, giữ nguyên đơn vị trong CSV”. Đó là chỉ dẫn dự án được đưa vào ngữ cảnh. Nếu quyền ghi đang mở, một dòng hướng dẫn không thay được gate bắt buộc. [Bộ nhớ và CLAUDE.md](https://code.claude.com/docs/en/memory)

**Skill** có thể chứa phương pháp đọc chứng từ: so phiên bản, đối chiếu đơn vị, ghi câu hỏi còn mở. **Hook** có thể kiểm tra ở sự kiện trước tool call, chẳng hạn từ chối thao tác ngoài danh sách được phép. Phải kiểm đường thực thi nào thật sự đi qua hook. Một script độc lập gọi thẳng cơ sở dữ liệu vẫn cần chính sách ở cơ sở dữ liệu. [Skills](https://code.claude.com/docs/en/skills) · [Hooks](https://code.claude.com/docs/en/hooks)

**Subagent** có thể đọc riêng sổ tay đóng gói rồi trả mã đoạn và điều kiện áp dụng cho phiên chính. Hãy giới hạn tool và ngân sách cho vai trò đó, ghi nguồn và kiểm lại kết quả trước khi dùng. **MCP** cung cấp giao thức giữa client và server để tìm và gọi tool. Nếu kho công bố tool đọc phiếu qua MCP, server thực hiện lệnh và dịch vụ kho kiểm danh tính tại đích. Hai cơ chế giải quyết hai việc khác nhau: chia nhiệm vụ và nối công cụ. [Subagents](https://code.claude.com/docs/en/sub-agents) · [Kiến trúc MCP](https://modelcontextprotocol.io/docs/learn/architecture)

![Đường đi của phiên có bộ đọc MCP từ xa](../assets/g07-session.svg)

*Hình 3. Đây là một thiết kế cho bộ đọc từ xa. Sandbox bao quanh tiến trình cục bộ. Gate kiểm yêu cầu cụ thể trước khi chuyển ra ngoài. Quyền của tài khoản server tại kho là một ranh giới độc lập.*

## Góc đào sâu · ngắt mạng giữa lúc xem và duyệt

Giả sử Mai đọc biên nhận ở phiên bản 1. Khi cô mở lại cửa sổ, Hà đã sửa bản nháp thành phiên bản 2. Resume phiên có thể khôi phục đoạn hội thoại cũ nguyên vẹn. Điều cần kiểm khi Mai bấm duyệt lại là phiên bản hiện tại trong kho nghiệp vụ. Nếu đã đổi, trả kết quả từ chối, hiển thị bản mới và giữ lịch sử. Một phiên khôi phục thành công vẫn có thể mang quan sát hết hạn.

## Chạy một hồ sơ xuyên suốt

Chạy `python examples/phien_g07.py` ở thư mục gốc. Chương trình lấy đúng hai bảng CSV mẫu, chạy fixture đọc biên nhận, tạo nháp và mô phỏng người dùng cố duyệt bản cũ trước khi xem lại. Không có kết nối mạng hay thư gửi ra ngoài.

```text
G07 +1
cho_duyet
da_tao
cho_duyet
tu_choi_phien_ban_hoac_trang_thai
da_duyet
1 tao
2 cho_duyet
3 da_duyet
```

Ba dòng cuối là sự kiện đọc từ SQLite. Lần duyệt cũ không làm tăng phiên bản. Một lỗi thường gặp là đếm lần bấm nút làm số lần duyệt thành công. Hãy đối chiếu ba hàng audit với hai lần bấm trước khi thiết kế chỉ số vận hành.

## Bài tập có lời giải

Rút quyền đọc G07 trước khi chạy bước fixture. Dự đoán số bản nháp mới và số lần gọi đích. Cả hai đều bằng không: harness từ chối trước adapter và chương trình dừng trước lúc tạo nháp. Nếu người chạy chỉ xóa G07 khỏi phần văn bản hướng dẫn, test quyền sẽ không chứng minh được điều đó. Hãy thay đổi tập quyền thực tế truyền vào hàm.

## Tóm tắt

Quyết định runtime bắt đầu từ người chịu trách nhiệm cho một phiên lỗi. Kiểm tra riêng dữ liệu model nhìn thấy, quyền tiến trình có thể dùng và danh tính được dịch vụ đích chấp nhận. Cuối cùng, quay lại cùng một ca thử để kiểm tra rằng đổi runtime vẫn giữ được bằng chứng và điểm dừng.
