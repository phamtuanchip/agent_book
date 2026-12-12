# Phụ lục A. Thuật ngữ (Anh / Việt / ô tô)

Cột thứ ba là hình ảnh dùng xuyên suốt cuốn sách (chương 0). Sách giữ thuật ngữ tiếng Anh khi đó là tên trong sản phẩm
hoặc trong code; cột thứ hai là cách gọi tiếng Việt.

| Thuật ngữ | Tiếng Việt | Trong chiếc xe | Nghĩa |
|---|---|---|---|
| Agent | Tác tử / agent | Tài xế trong xe đang đi một chuyến | Một model chạy trong vòng lặp có công cụ |
| Agent loop, turn | Vòng lặp agent, lượt | Một chu kỳ nhìn → quyết định → hành động | Ngữ cảnh → model → tool call → kết quả → lặp lại |
| Model (LLM) | Mô hình ngôn ngữ lớn | Tài xế | Đọc ngữ cảnh và quyết định nói hay làm gì |
| Prompt | Lời nhắc / yêu cầu | Yêu cầu chuyến đi | Văn bản gửi cho model |
| System prompt | Lời nhắc hệ thống | Sổ tay tài xế | Chỉ dẫn thường trực cho một vai trò |
| Token | Token | Nhiên liệu | Đơn vị văn bản model đọc và viết; đơn vị tính tiền |
| Context window | Cửa sổ ngữ cảnh | Tầm nhìn và trí nhớ ngắn hạn | Mọi thứ model thấy trong một lượt |
| Tool, tool call | Công cụ, lời gọi công cụ | Bộ điều khiển hay phụ kiện; đạp một bàn đạp | Một hàm model yêu cầu harness chạy |
| Harness | Khung chạy agent | Động cơ và hệ truyền động | Chương trình chạy vòng lặp: ngữ cảnh, công cụ, quyền, hook, session |
| Claude Agent SDK | Bộ SDK agent của Claude | Khung gầm chạy được | Harness của Claude Code dưới dạng thư viện Python/TypeScript |
| Messages API | API Messages | Riêng động cơ | Truy cập model trực tiếp; bạn tự viết vòng lặp |
| Tool Runner | Bộ chạy công cụ | Động cơ + hộp số | Tiện ích trong SDK lặp qua các công cụ của bạn |
| Managed Agents | Agent được quản lý (dịch vụ) | Thuê xe kèm tài xế | Anthropic host vòng lặp và sandbox (beta) |
| Claude Code | Claude Code | Xe hoàn chỉnh của hãng | Agent lập trình của Anthropic (CLI, IDE, web) |
| Session | Phiên | Một chuyến đi | Một cuộc hội thoại đang chạy kèm lịch sử |
| Transcript | Bản ghi phiên | Đoạn ghi camera hành trình | Bản lưu của một session |
| Subagent | Agent con | Chiếc xe thứ hai đi làm việc vặt | Agent được agent khác khởi động, có ngữ cảnh riêng |
| Fork | Bản sao agent | Người phụ lái đã nghe hết | Subagent thừa hưởng hội thoại của bên gọi |
| Fresh subagent | Agent con mới | Người giao hàng cầm mảnh giấy | Subagent bắt đầu chỉ với bản giao việc |
| Brief | Bản giao việc | Mảnh giấy của người giao hàng | Chỉ dẫn đưa cho một subagent |
| Orchestrator / agent pool | Bộ điều phối agent | Người điều phối đội xe | Chạy và phối hợp nhiều agent |
| Workflow | Quy trình cố định | Lộ trình in sẵn | Các lần gọi model theo đường code bạn định sẵn |
| Guardrail | Rào chắn an toàn | Phanh, dây an toàn, dải phân cách | Luật hay cơ chế ngăn hành động không an toàn |
| Permission mode | Chế độ cấp quyền | Chìa khóa người giữ xe vs chìa khóa đầy đủ | Cách harness quyết định lời gọi nào cần duyệt |
| Sandbox | Hộp cát / môi trường cô lập | Bãi thử có rào | Cô lập bằng hệ điều hành hoặc container cho những gì agent chạy |
| Prompt injection | Tiêm lệnh qua nội dung | Biển báo giả | Chỉ dẫn giấu trong nội dung agent đọc |
| Hook | Hook / móc sự kiện | Cảm biến hay khóa liên động | Code harness chạy ở một sự kiện vòng đời |
| Observability | Khả năng quan sát | Đồng hồ đo và theo dõi đội xe | Trạng thái, sự kiện, vết và số liệu về agent |
| Dashboard | Bảng đồng hồ (táp-lô) | Táp-lô | Màn hình hiển thị trạng thái agent; nó không chạy agent |
| OpenTelemetry (OTel) | OpenTelemetry | Cổng chẩn đoán chuẩn OBD-II và bó dây tín hiệu | Chuẩn mở để phát và chuyển trace, metric, log; không phải màn hình, không phải bộ điều phối |
| Prompt caching | Bộ nhớ đệm prompt | Vé tháng cho con đường hằng ngày | Dùng lại phần đầu lặp lại với chi phí thấp hơn |
| Compaction | Nén ngữ cảnh | Bản tóm tắt "chặng đã đi" | Tóm tắt lịch sử cũ khi ngữ cảnh dài |
| Effort | Mức nỗ lực suy luận | Tài xế lái cẩn thận đến đâu | Thiết lập đánh đổi độ sâu suy luận lấy chi phí và tốc độ |
| Budget (turns, USD) | Hạn mức | Hạn mức thẻ xăng, bộ giới hạn tốc độ | Trần số lượt và chi tiêu cho mỗi lần chạy |
| MCP | MCP (giao thức ngữ cảnh mô hình) | Ổ cắm chuẩn | Model Context Protocol: cách chuẩn để kết nối công cụ và dữ liệu |
| Skill | Kỹ năng | Sách chuyên đề trong hộc găng tay | Chỉ dẫn đóng gói, nạp khi liên quan |
| Plugin | Plugin / gói mở rộng | Bộ phụ kiện | Gói gồm skill, agent, command, hook và MCP server |
| Memory | Bộ nhớ dài hạn | Sổ nhật ký | Ghi chú giữ qua các session |
| CLAUDE.md / AGENTS.md | Tệp hướng dẫn dự án | Nội quy trong hộc găng tay | Chỉ dẫn dự án thường trực nạp vào mọi session |
| Git worktree | Cây làm việc git | Khoang riêng trong gara | Bản checkout thứ hai cho việc song song, cô lập |
| Human in the loop | Con người trong vòng lặp | Chữ ký của chủ xe | Người duyệt trước hành động không đảo ngược được |
| Governance | Quản trị | Bằng lái, đăng ký, bảo hiểm | Chính sách, kiểm toán và trách nhiệm với agent |
| Eval | Bài đánh giá | Đường thử, đăng kiểm | Tập việc cố định có chấm điểm, để đo thay đổi |
| Trial, grader | Lần chạy thử, bộ chấm | Một vòng chạy, giám khảo | Một lần chạy một task eval; thứ chấm điểm nó |
| Agent platform | Nền tảng agent | Đại lý ô tô | Dịch vụ chạy agent cho nhiều người dùng một cách an toàn, có giới hạn, sổ sách và hóa đơn |
| Tenant | Khách thuê / tổ chức khách hàng | Một tài khoản khách hàng | Một khách hàng được cô lập của nền tảng |
| Dispatcher | Bộ điều phối công việc | Quầy đặt chỗ | Kiểm tra, áp ngân sách, xếp hàng và chạy job |
| Runner (adapter) | Bộ chạy (bộ chuyển đổi) | Khoang xưởng | Chạy một agent cho một job qua một harness |
| Ledger | Sổ cái | Sổ nhật ký và kế toán | Bản ghi job, sự kiện, chi phí và kiểm toán |
| Credential proxy | Proxy cấp thông tin xác thực | Tủ chìa khóa | Gắn khóa bí mật vào yêu cầu đi ra để agent không bao giờ giữ chúng |
| Trust zone | Vùng tin cậy | Khu vực có hàng rào trong đại lý | Nhóm thành phần có cùng mức tin cậy, cũng là ranh giới triển khai |
| Independent platform | Nền tảng độc lập | Đại lý đa thương hiệu | Nền tảng có hợp đồng và sổ sách không phụ thuộc một hãng |
| Manufacturer (vendor) | Hãng sản xuất | Nhà sản xuất ô tô | Nhà cung cấp model và harness (Anthropic và các hãng khác) |
| A2A | Giao thức agent-với-agent | Các đại lý gọi điện cho nhau | Giao thức mở để agent nói chuyện giữa các hệ thống |
