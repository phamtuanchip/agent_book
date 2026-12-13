# Phụ lục B. Nguồn tham khảo và đọc thêm (kiểm tra ngày 2026-12-12)

Ưu tiên nguồn chính thức. Các tính năng đánh dấu *beta* hoặc *research preview* thay đổi thường xuyên; hãy xem trang
hiện hành trước khi dựa vào một chi tiết. Chương 17 có danh sách nguồn riêng cho các hãng khác. Hầu hết tài liệu gốc
bằng tiếng Anh.

## Bắt đầu từ đây (cho người mới hoàn toàn)

- Building effective agents (workflow và agent, năm mẫu), Anthropic, 12/2024:
  https://www.anthropic.com/engineering/building-effective-agents
- How Claude Code works (vòng lặp agent, bằng lời đơn giản): https://code.claude.com/docs/en/how-claude-code-works
- Tổng quan Claude Agent SDK: https://code.claude.com/docs/en/agent-sdk/overview
- Quickstart của Agent SDK: https://code.claude.com/docs/en/agent-sdk/quickstart
- Tổng quan các model Claude: https://platform.claude.com/docs/en/about-claude/models/overview
- Bảng giá: https://platform.claude.com/docs/en/about-claude/pricing

## Vòng lặp và harness (chương 1-3)

- Tổng quan tool use (Messages API): https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
- Cửa sổ ngữ cảnh: https://platform.claude.com/docs/en/build-with-claude/context-windows
- Tool Runner (beta; `@beta_tool`, `max_iterations`, `until_done`): https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-runner
- Agent SDK, agent loop (loại message, giới hạn, chế độ quyền, subtype của kết quả):
  https://code.claude.com/docs/en/agent-sdk/agent-loop
- Agent SDK, tham chiếu Python: https://code.claude.com/docs/en/agent-sdk/python
- Agent SDK, session: https://code.claude.com/docs/en/agent-sdk/sessions · lưu trữ session:
  https://code.claude.com/docs/en/agent-sdk/session-storage
- Tổng quan Managed Agents (beta): https://platform.claude.com/docs/en/managed-agents/overview · quickstart:
  https://platform.claude.com/docs/en/managed-agents/quickstart · sandbox tự host:
  https://platform.claude.com/docs/en/managed-agents/self-hosted-sandboxes
- Subagent trong Claude Code (định dạng file, agent dựng sẵn, fork): https://code.claude.com/docs/en/sub-agents
- Subagent trong Agent SDK (`AgentDefinition`, giới hạn độ sâu/đồng thời/chi tiêu): https://code.claude.com/docs/en/agent-sdk/subagents
- Mã nguồn và changelog của Agent SDK Python: https://github.com/anthropics/claude-agent-sdk-python
- Các demo Agent SDK: https://github.com/anthropics/claude-agent-sdk-demos

## Nhiều agent (chương 4)

- How we built our multi-agent research system: https://www.anthropic.com/engineering/multi-agent-research-system
- Dynamic workflows trong Claude Code: https://code.claude.com/docs/en/workflows
- Agent teams: https://code.claude.com/docs/en/agent-teams

## Ngữ cảnh và công cụ (chương 5-6)

- Effective context engineering for AI agents: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Tổng quan prompt engineering: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- Memory và CLAUDE.md: https://code.claude.com/docs/en/memory
- Skill: https://code.claude.com/docs/en/skills · Equipping agents with Agent Skills:
  https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Writing effective tools for agents: https://www.anthropic.com/engineering/writing-tools-for-agents
- Công cụ tự viết trong Agent SDK (`@tool`, `create_sdk_mcp_server`): https://code.claude.com/docs/en/agent-sdk/custom-tools
- Agent SDK và MCP: https://code.claude.com/docs/en/agent-sdk/mcp · Claude Code và MCP: https://code.claude.com/docs/en/mcp
- Introducing the Model Context Protocol: https://www.anthropic.com/news/model-context-protocol
- Đặc tả MCP: https://modelcontextprotocol.io/specification/2025-06-18
- Plugin: https://code.claude.com/docs/en/plugins/overview
- Agent SDK, tool search (`ENABLE_TOOL_SEARCH`, các ngoại lệ): https://code.claude.com/docs/en/agent-sdk/tool-search

## An toàn, hook, quan sát (chương 7-9)

- Quyền trong Agent SDK: https://code.claude.com/docs/en/agent-sdk/permissions
- Chế độ quyền (gồm auto mode): https://code.claude.com/docs/en/permission-modes
- Sandboxing: https://code.claude.com/docs/en/sandboxing · Beyond permission prompts (bài kỹ thuật):
  https://www.anthropic.com/engineering/claude-code-sandboxing
- Triển khai an toàn Agent SDK: https://code.claude.com/docs/en/agent-sdk/secure-deployment
- Hook của Claude Code (sự kiện, JSON qua stdin, exit code): https://code.claude.com/docs/en/hooks
- Hook của Agent SDK: https://code.claude.com/docs/en/agent-sdk/hooks
- Cấu hình (settings): https://code.claude.com/docs/en/settings
- Agent view: https://code.claude.com/docs/en/agent-view
- Status line: https://code.claude.com/docs/en/statusline · chi phí và `/usage`: https://code.claude.com/docs/en/costs
- Remote Control: https://code.claude.com/docs/en/remote-control
- Giám sát (OpenTelemetry): https://code.claude.com/docs/en/monitoring-usage
- Quan sát trong Agent SDK: https://code.claude.com/docs/en/agent-sdk/observability
- Phân tích cho nhóm: https://code.claude.com/docs/en/analytics
- Claude Code Analytics API: https://platform.claude.com/docs/en/manage-claude/claude-code-analytics-api
- Usage and Cost Analytics API: https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api
- Quan sát session của Managed Agents: https://platform.claude.com/docs/en/managed-agents/session-observability

## Chi phí, độ tin cậy, evals (chương 10-12)

- Theo dõi chi phí trong Agent SDK: https://code.claude.com/docs/en/agent-sdk/cost-tracking
- Effective harnesses for long-running agents: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Demystifying evals for AI agents: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Define success criteria and build evaluations: https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- Blog kỹ thuật của Anthropic (mục lục): https://www.anthropic.com/engineering

## Agent không người trông và quản trị (chương 13-14)

- Claude Code on the web: https://code.claude.com/docs/en/claude-code-on-the-web
- Session: https://code.claude.com/docs/en/sessions
- Routines: https://code.claude.com/docs/en/routines · scheduled tasks: https://code.claude.com/docs/en/scheduled-tasks
- GitHub Actions: https://code.claude.com/docs/en/github-actions
- Giấy phép, điều khoản và thương hiệu của Agent SDK: xem mục "License and terms" và "Branding guidelines" trong
  https://code.claude.com/docs/en/agent-sdk/overview · Commercial Terms: https://www.anthropic.com/legal/commercial-terms
- GitHub REST, tạo pull request (trường `draft`, giới hạn theo gói): https://docs.github.com/en/rest/pulls/pulls
- Slack, gửi tin bằng incoming webhook (`{"text": ...}`): https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks/
- GitHub Actions, sự kiện `schedule`: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- crontab(5): https://man7.org/linux/man-pages/man5/crontab.5.html

## Xây nền tảng (chương 18-19)

- Hosting Agent SDK (mô hình tiến trình con, mẫu session, tài nguyên, cô lập đa tenant, hạn chế đã biết):
  https://code.claude.com/docs/en/agent-sdk/hosting
- Cookbook hosting (Docker, Modal, Kubernetes): https://github.com/anthropics/claude-cookbooks/tree/main/claude_agent_sdk/hosting
- Scaling Managed Agents: decoupling the brain from the hands: https://www.anthropic.com/engineering/managed-agents
- Quy ước ngữ nghĩa OpenTelemetry cho AI tạo sinh: https://opentelemetry.io/docs/specs/semconv/gen-ai/
- AGENTS.md: https://agents.md
- Giao thức A2A: https://github.com/a2aproject/A2A
- Tài liệu Claude API (trang chủ): https://platform.claude.com/docs

## Hệ sinh thái Claude (chương 20, mở ngày 2026-12-13)

- Models overview (dòng model, giá, model ID theo kênh): https://platform.claude.com/docs/en/about-claude/models/overview
- Pricing: https://platform.claude.com/docs/en/about-claude/pricing
- Prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- Compaction: https://platform.claude.com/docs/en/build-with-claude/compaction-threshold
- Memory tool: https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool
- Files API: https://platform.claude.com/docs/en/build-with-claude/files
- Agent Skills: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- Claude Managed Agents (beta): https://platform.claude.com/docs/en/managed-agents/overview
- Managed Agents memory stores: https://platform.claude.com/docs/en/managed-agents/memory
- Plugin marketplaces của Anthropic: https://code.claude.com/docs/en/plugins/anthropic-marketplaces
- Scheduled tasks trong Claude Code: https://code.claude.com/docs/en/routines
- Claude Cowork: https://claude.com/product/cowork
- Claude in Chrome: https://claude.com/claude-for-chrome
- Claude for Microsoft 365: https://claude.com/claude-for-excel
- Claude Design: https://claude.com/product/claude-design và https://www.anthropic.com/news/claude-design-anthropic-labs
- Claude Tag (Slack): https://code.claude.com/docs/en/claude-tag
- Claude Security (public beta): https://claude.com/product/claude-security và https://code.claude.com/docs/en/claude-security
- Claude's constitution: https://www.anthropic.com/constitution
- Access Transparency: https://platform.claude.com/docs/en/manage-claude/access-transparency
- Ảnh tham khảo của bên thứ ba (không phải nguồn chính thức, chỉ dùng làm danh sách kiểm tra):
  [`assets/reference/claude-ecosystem-infographic.gif`](../assets/reference/claude-ecosystem-infographic.gif), tác
  giả Rakesh Gohel.

## Code mẫu thêm ở lần biên soạn 2026-12-13

- Skill của Claude Code (frontmatter, `${CLAUDE_SKILL_DIR}`): https://code.claude.com/docs/en/skills
- MCP Python SDK (`MCPServer`, `Client`), kiểm tra với mcp 2.3.0: https://github.com/modelcontextprotocol/python-sdk
- Giám sát Claude Code bằng OpenTelemetry (`agent_id`, `parent_agent_id`, `session.id`, `cost_usd`): https://code.claude.com/docs/en/monitoring-usage
- File exporter của OpenTelemetry Collector (contrib): https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/exporter/fileexporter
- OWASP CSRF và JWT cheat sheets: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html ·
  https://cheatsheetseries.owasp.org/cheatsheets/JSON_Web_Token_for_Java_Cheat_Sheet.html

## Cách kiểm tra các nguồn này

Các trang trên code.claude.com, platform.claude.com và anthropic.com được mở ngày 2026-12-12; code mẫu được kiểm tra
với `claude-agent-sdk` 0.2.193 và `anthropic` 2.20.0 từ PyPI. Đặc tả MCP, OpenTelemetry, AGENTS.md và các liên kết
GitHub là trang của chính các dự án, được tài liệu chính thức liên kết tới, và chưa được mở lại cho lần biên soạn này.
