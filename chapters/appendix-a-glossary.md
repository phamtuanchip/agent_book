# Appendix A. Glossary (English / Vietnamese / car analogy)

The third column is the picture used throughout the book (Chapter 0).

| Term | Vietnamese | In the car | Meaning |
|---|---|---|---|
| Agent | Tác tử / agent | A driver in a car on a trip | A model in a loop with tools |
| Agent loop, turn | Vòng lặp agent, lượt | One look → decide → act cycle | Context → model → tool calls → results → repeat |
| Model (LLM) | Mô hình ngôn ngữ lớn | The driver | Reads the context and decides what to say or do |
| Prompt | Lời nhắc / yêu cầu | The trip request | The text sent to the model |
| System prompt | Lời nhắc hệ thống | The driver's handbook | Standing instructions for a role |
| Token | Token | Fuel | Unit of text the model reads and writes; unit of billing |
| Context window | Cửa sổ ngữ cảnh | Field of view and short-term memory | Everything the model sees in one turn |
| Tool, tool call | Công cụ, lời gọi công cụ | A control or accessory; pressing a pedal | A function the model asks the harness to run |
| Harness | Khung chạy agent | Engine and drivetrain | The program that runs the loop: context, tools, permissions, hooks, sessions |
| Claude Agent SDK | Bộ SDK agent của Claude | Rolling chassis | Claude Code's harness as a Python/TypeScript library |
| Messages API | API Messages | Engine only | Direct model access; you write the loop |
| Tool Runner | Bộ chạy công cụ | Engine + gearbox | SDK helper that loops over your own tools |
| Managed Agents | Agent được quản lý (dịch vụ) | Leasing with chauffeur | Anthropic hosts the loop and the sandbox (beta) |
| Claude Code | Claude Code | The manufacturer's finished car | Anthropic's coding agent (CLI, IDE, web) |
| Session | Phiên | One trip | One running conversation with its history |
| Transcript | Bản ghi phiên | Dashcam recording | The saved record of a session |
| Subagent | Agent con | A second car on an errand | An agent started by another agent, with its own context |
| Fork | Bản sao agent | A co-driver who heard everything | A subagent that inherits the caller's conversation |
| Fresh subagent | Agent con mới | A courier with a note | A subagent that starts with only its brief |
| Brief | Bản giao việc | The courier's note | The instructions handed to a subagent |
| Orchestrator / agent pool | Bộ điều phối agent | Fleet dispatcher | Runs and coordinates many agents |
| Workflow | Quy trình cố định | A printed route plan | Model calls along code paths you defined |
| Guardrail | Rào chắn an toàn | Brakes, seat belts, barriers | A rule or mechanism that prevents unsafe actions |
| Permission mode | Chế độ cấp quyền | Valet key vs full key | How the harness decides which tool calls need approval |
| Sandbox | Hộp cát / môi trường cô lập | Fenced test yard | OS or container isolation for what the agent runs |
| Prompt injection | Tiêm lệnh qua nội dung | A fake road sign | Instructions hidden in content the agent reads |
| Hook | Hook / móc sự kiện | Sensor or interlock | Code run by the harness on a lifecycle event |
| Observability | Khả năng quan sát | Instruments and fleet tracking | State, events, traces and metrics about agents |
| Dashboard | Đồng hồ taplo | Instrument panel | A monitor that shows agents' state; it does not run them |
| OpenTelemetry (OTel) | OpenTelemetry | Standard telematics | Open standard for traces, metrics and logs |
| Prompt caching | Bộ nhớ đệm prompt | Season pass for a daily road | Reusing a repeated prefix at lower cost |
| Compaction | Nén ngữ cảnh | "Trip so far" summary | Summarizing old history when the context is long |
| Effort | Mức nỗ lực suy luận | How carefully the driver drives | A setting that trades reasoning depth for cost and speed |
| Budget (turns, USD) | Hạn mức | Fuel card limit, speed limiter | Caps on turns and spend per run |
| MCP | MCP (giao thức ngữ cảnh mô hình) | Standard socket | Model Context Protocol: a standard way to connect tools and data |
| Skill | Kỹ năng | Specialist manual in the glovebox | Packaged instructions loaded when relevant |
| Plugin | Plugin / gói mở rộng | Accessory kit | A bundle of skills, agents, commands, hooks and MCP servers |
| Memory | Bộ nhớ dài hạn | Logbook | Notes kept across sessions |
| CLAUDE.md / AGENTS.md | Tệp hướng dẫn dự án | House rules in the glovebox | Standing project instructions loaded into every session |
| Git worktree | Cây làm việc git | A separate garage bay | A second checkout for parallel, isolated work |
| Human in the loop | Con người trong vòng lặp | The owner's signature | Human approval before irreversible actions |
| Governance | Quản trị | Licences, registration, insurance | Policies, audit and accountability for agents |
| Eval | Bài đánh giá | Test track, inspection | A fixed task set with grading, to measure changes |
| Trial, grader | Lần chạy thử, bộ chấm | One lap, the judge | One run of an eval task; what scores it |
| Agent platform | Nền tảng agent | The dealership | A service that runs agents for many users safely, with limits, records and billing |
| Tenant | Khách thuê / tổ chức khách hàng | A customer account | An isolated customer of a platform |
| Dispatcher | Bộ điều phối công việc | Booking desk | Validates, budgets, queues and runs jobs |
| Runner (adapter) | Bộ chạy (bộ chuyển đổi) | Workshop bay | Runs one agent on one job through one harness |
| Ledger | Sổ cái | Logbook and accounts | Jobs, events, costs and audit records |
| Credential proxy | Proxy cấp thông tin xác thực | Key cabinet | Adds secrets to outbound requests so agents never hold them |
| Independent platform | Nền tảng độc lập | Multi-brand dealer | A platform whose contracts and records do not depend on one vendor |
| Manufacturer (vendor) | Hãng sản xuất | Car maker | The model and harness provider (Anthropic, others) |
| A2A | Giao thức agent-với-agent | Dealers phoning each other | An open protocol for agents to talk across systems |
