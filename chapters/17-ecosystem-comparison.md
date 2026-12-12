# 17. So sánh các hệ sinh thái agent: Claude, OpenAI, GitHub Copilot, Google

**Trạng thái:** Nháp · **Mục tiêu:** người đọc thấy hệ sinh thái nào có khối xây dựng nào, và điều gì là riêng của
mỗi bên.

> **Trong chiếc xe.** Anthropic là một hãng sản xuất trong số nhiều hãng. OpenAI, GitHub (Copilot) và Google cũng làm
> động cơ, khung gầm và xe hoàn chỉnh, với những cái tên khác nhau cho cùng bộ phận. Một đại lý đa thương hiệu (nền
> tảng agent độc lập, [chương 18](18-agent-platform-architecture.md)) cần biết bộ phận nào thay lẫn được (MCP,
> AGENTS.md, OpenTelemetry) và bộ phận nào không.

> Ảnh chụp tại ngày 2026-12-12. Thị trường này thay đổi hằng tháng: năm 2026 Google thay Gemini CLI bằng Antigravity
> CLI (`agy`) và đang khép lại Jules, còn OpenAI đóng Agent Builder (AgentKit) để chuyển sang Agents SDK. Hãy đối chiếu
> từng dòng với nguồn trước khi dựa vào. Mã trong ngoặc vuông trỏ tới danh sách nguồn. "Không tìm thấy" nghĩa là không
> tìm thấy trong tài liệu, không có nghĩa là không thể tồn tại.

## Ma trận tính năng

| # | Tính năng | Claude | OpenAI | GitHub Copilot | Google |
|---|---|---|---|---|---|
| 1 | CLI agent lập trình chạy cục bộ | Có: Claude Code [C1] | Có: Codex CLI [O1] | Có: Copilot CLI [P1] | Có: Antigravity CLI. Gemini CLI nay chỉ cho enterprise/API key [G1][G10] |
| 2 | Tích hợp IDE | Có: VS Code, JetBrains, ứng dụng desktop [C2] | Có: extension IDE, ứng dụng desktop [O2] | Có: agent mode trong VS Code, Visual Studio, JetBrains và các IDE khác [P2] | Có: ứng dụng Antigravity + nhiều extension IDE [G2] |
| 3 | Agent trên cloud / bất đồng bộ mở PR | Có: Claude Code on the web [C3] | Có: Codex Cloud, `@codex` trên PR [O3] | Có: cloud agent; giao issue → PR nháp [P3] | Một phần: Antigravity Remote Agents [G2]; Jules đang khép lại [G9] |
| 4 | Theo dõi/điều khiển từ điện thoại hoặc web | Có: ứng dụng mobile/web, Remote Control [C4] | Có: ứng dụng ChatGPT [O4] | Có: GitHub Mobile Agent Tasks [P4] | Có: Remote Control, web [G2] |
| 5 | SDK để nhúng harness | Claude Agent SDK: Python, TS [C5] | Codex SDK (TS, Python), App Server; Agents SDK [O5][O6] | Copilot SDK: TS, Python, Go, .NET, Java, Rust (GA 2026-06; vài trang vẫn ghi preview) [P5] | Antigravity SDK (Python, preview) [G4]; ADK: Python, TS, Go, Java [G7] |
| 6 | Môi trường chạy agent do hãng host (hãng chạy vòng lặp + sandbox) | Có: Managed Agents (beta) [C6] | Một phần: Codex Cloud là một sản phẩm; sandbox của Agents SDK chạy trên nhà cung cấp bên thứ ba [O6] | Một phần: cloud agent + Agent Tasks REST API (preview) [P6] | Có: Gemini API Managed Agents (preview) [G5], Agent Runtime (trước là Vertex AI Agent Engine) [G6] |
| 7 | Subagent / nhiều agent | Có: subagent, agent teams [C7] | Có: subagent của Codex [O7]; subagent của Agents SDK "sắp có" [O6] | Có: subagent trong CLI, custom agent trong SDK [P1] | Có: subagent [G3]; ADK nhiều agent [G7] |
| 8 | Định nghĩa agent tùy biến | Có: `.claude/agents/*.md` [C7] | Có: file cấu hình agent [O7] | Có: Markdown + YAML frontmatter [P1] | Một phần: plugin có thể đóng gói agent [G2] |
| 9 | Hook / sự kiện vòng đời | Có [C8] | Có [O8] | Có: CLI, cloud agent, SDK [P7] | Có: hook shell dạng JSON; hook agent của Gemini API [G2][G5] |
| 10 | Quyền / sandbox hệ điều hành | Có: chế độ quyền; sandbox Seatbelt/bubblewrap [C9] | Có: duyệt, sandbox, auto-review [O9] | Có: cho phép/cấm công cụ, sandbox cục bộ [P8] | Một phần: chế độ review/auto; sandbox terminal tắt mặc định [G2] |
| 11 | MCP client / server | Client; server qua `claude mcp serve` [C10] | Client; chế độ MCP server đã bỏ, thay bằng App Server [O10] | Client; không tìm thấy server; Copilot Extensions cũ được thay bằng MCP [P9] | Client + MCP Apps; không tìm thấy server [G2] |
| 12 | Skill / plugin / marketplace | Có [C11] | Có: skill, plugin [O11] | Có: skill, plugin, extension CLI [P1] | Có: skill, plugin (trước là extension) [G1][G2] |
| 13 | File chỉ dẫn | CLAUDE.md, rules, auto memory; đọc được AGENTS.md [C12] | AGENTS.md [O12] | copilot-instructions.md, AGENTS.md, CLAUDE.md, GEMINI.md (tùy bề mặt) [P2] | AGENTS.md; GEMINI.md cũ [G11][G2] |
| 14 | Quan sát | OpenTelemetry, dashboard phân tích, theo dõi chi phí [C13] | Phân tích enterprise, Compliance API; OTel chỉ có trong hướng dẫn bên thứ ba [O13] | OpenTelemetry cho CLI, ứng dụng, SDK [P10] | Một phần: quan sát trong SDK, tracing của ADK [G4][G7] |
| 15 | Lịch / tự động hóa | Có: Routines, `/loop`, scheduled tasks [C14] | Có: scheduled tasks, kích hoạt theo sự kiện [O14] | Có: Automations của cloud agent [P11] | Có: Automations (cron) [G2][G3] |
| 16 | Giao thức agent-với-agent (A2A) | Không tìm thấy | Không tìm thấy | Không tìm thấy (Copilot Studio là sản phẩm riêng) | Có: Google tạo ra A2A (v1); ADK hỗ trợ A2A [G8] |
| 17 | Giá; giấy phép CLI | Gói thuê bao hoặc token API [C15]; CLI độc quyền [C16] | Gói ChatGPT hoặc API [O15]; CLI Apache-2.0 [O16] | Gói Copilot; cloud agent dùng phút Actions + AI credits [P11]; CLI độc quyền [P12] | AI Pro/Ultra, Enterprise hoặc trả theo dùng [G2]; Gemini CLI Apache-2.0, không tìm thấy giấy phép của Antigravity CLI [G10] |

## Điều riêng của mỗi bên

- **Claude:** môi trường chạy agent do hãng host, tự cấu hình được, tiến xa nhất (Managed Agents, beta, tính theo giờ
  session cộng token), và sandbox cấp hệ điều hành cho agent cục bộ được tài liệu hóa kỹ nhất.
- **OpenAI:** CLI lập trình chủ lực duy nhất hiện nay là mã nguồn mở (Apache-2.0). Phần tích hợp chuyển từ MCP server
  sang App Server dùng JSON-RPC.
- **GitHub Copilot:** tích hợp GitHub sâu nhất (một issue thành một PR, tự động hóa theo sự kiện repo) và SDK phủ nhiều
  ngôn ngữ nhất.
- **Google:** tạo ra A2A và đưa nó vào ADK và Agent Runtime, có độ phủ IDE rộng nhất, nhưng dòng sản phẩm thay đổi
  nhiều nhất trong năm 2026.
- **Đang hội tụ:** cả bốn đều đã có CLI, hỗ trợ IDE, hook, MCP client, skill/plugin, subagent và lịch chạy. File chỉ
  dẫn đang hội tụ về **AGENTS.md**.

## Điều này có ý nghĩa gì với người xây dựng

- Các khái niệm trong sách (vòng lặp, harness, guardrail, hook, quan sát) dùng được qua các hệ sinh thái; chỉ có tên gọi
  là khác.
- Giữ chỉ dẫn dự án mang đi được (AGENTS.md cộng một file mỏng riêng cho từng hãng), giữ công cụ sau MCP, và nuôi màn
  hình theo dõi bằng định dạng mở (OpenTelemetry, hook ghi JSON).

## Nguồn

- **C1** https://code.claude.com/docs/en/overview · **C2** https://code.claude.com/docs/en/vs-code, https://code.claude.com/docs/en/jetbrains · **C3** https://code.claude.com/docs/en/claude-code-on-the-web · **C4** https://code.claude.com/docs/en/remote-control, https://code.claude.com/docs/en/mobile · **C5** https://code.claude.com/docs/en/agent-sdk/overview · **C6** https://platform.claude.com/docs/en/managed-agents/overview · **C7** https://code.claude.com/docs/en/sub-agents, https://code.claude.com/docs/en/agent-teams · **C8** https://code.claude.com/docs/en/hooks · **C9** https://code.claude.com/docs/en/permission-modes, https://code.claude.com/docs/en/sandboxing · **C10** https://code.claude.com/docs/en/mcp · **C11** https://code.claude.com/docs/en/skills, https://code.claude.com/docs/en/plugins/overview · **C12** https://code.claude.com/docs/en/memory · **C13** https://code.claude.com/docs/en/monitoring-usage, https://code.claude.com/docs/en/analytics · **C14** https://code.claude.com/docs/en/routines, https://code.claude.com/docs/en/scheduled-tasks · **C15** https://code.claude.com/docs/en/costs · **C16** https://github.com/anthropics/claude-code/blob/main/LICENSE.md
- **O1** https://learn.chatgpt.com/docs/codex/cli · **O2** https://learn.chatgpt.com/docs/codex/ide · **O3** https://learn.chatgpt.com/docs/cloud, https://developers.openai.com/codex/integrations/github · **O4** https://learn.chatgpt.com/docs/mobile · **O5** https://learn.chatgpt.com/docs/codex-sdk, https://learn.chatgpt.com/docs/app-server · **O6** https://openai.com/index/the-next-evolution-of-the-agents-sdk/ · **O7** https://learn.chatgpt.com/docs/agent-configuration/subagents · **O8** https://learn.chatgpt.com/docs/hooks · **O9** https://learn.chatgpt.com/docs/sandboxing, https://learn.chatgpt.com/docs/agent-approvals-security · **O10** https://learn.chatgpt.com/docs/extend/mcp, https://learn.chatgpt.com/docs/mcp-server · **O11** https://learn.chatgpt.com/docs/skills-and-plugins · **O12** https://learn.chatgpt.com/docs/agent-configuration/agents-md · **O13** https://learn.chatgpt.com/docs/enterprise/workspace-analytics · **O14** https://learn.chatgpt.com/docs/automations · **O15** https://learn.chatgpt.com/docs/pricing · **O16** https://github.com/openai/codex · **O17** https://openai.com/index/introducing-agentkit/
- **P1** https://docs.github.com/en/copilot/concepts/agents/copilot-cli/comparing-cli-features · **P2** https://docs.github.com/en/copilot/reference/custom-instructions-support · **P3** https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-github · **P4** https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/use-cloud-agent-on-mobile · **P5** https://github.blog/changelog/2026-06-02-copilot-sdk-is-now-generally-available/ · **P6** https://github.blog/changelog/2026-05-13-start-copilot-cloud-agent-tasks-via-the-rest-api/ · **P7** https://docs.github.com/en/copilot/reference/hooks-reference · **P8** https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/allowing-tools · **P9** https://github.blog/changelog/2025-09-24-deprecate-github-copilot-extensions-github-apps/ · **P10** https://docs.github.com/en/copilot/reference/enterprise-administrators/opentelemetry-reference · **P11** https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-automations · **P12** https://github.com/github/copilot-cli/blob/main/LICENSE.md
- **G1** https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/ · **G2** https://antigravity.google/docs/features · **G3** https://antigravity.google/blog/google-io-2026-feature-deep-dive · **G4** https://antigravity.google/blog/introducing-google-antigravity-sdk · **G5** https://ai.google.dev/gemini-api/docs/agents · **G6** https://docs.cloud.google.com/gemini-enterprise-agent-platform/release-notes · **G7** https://google.github.io/adk-docs · **G8** https://github.com/a2aproject/A2A · **G9** (secondary) https://techradar.com/pro/google-kills-off-jules-its-ai-coding-agent-which-promised-to-do-all-the-jobs-you-didnt-want-to · **G10** https://github.com/google-gemini/gemini-cli · **G11** https://docs.flutter.dev/ai/antigravity-cli

Lưu ý từ quá trình nghiên cứu: định dạng file subagent của Codex, cấu hình OpenTelemetry của Codex, danh sách IDE của
Copilot và `claude mcp serve` chỉ được xác nhận qua đoạn trích kết quả tìm kiếm; ngày đóng Jules lấy từ nguồn thứ cấp.
