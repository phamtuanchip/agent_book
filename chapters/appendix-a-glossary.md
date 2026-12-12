# Appendix A. Glossary (English / Vietnamese)

| Term | Vietnamese | Meaning |
|---|---|---|
| Agent | Tác tử / agent | A model in a loop with tools |
| Harness | Khung chạy agent | The program that runs the loop: context, tools, permissions, hooks, sessions |
| Orchestrator / agent pool | Bộ điều phối agent | Runs and coordinates many agents |
| Subagent | Agent con | An agent started by another agent, with its own context |
| Fork | Bản sao agent | A subagent that inherits the caller's conversation |
| Guardrail | Rào chắn an toàn | A rule or mechanism that prevents unsafe actions |
| Hook | Hook / móc sự kiện | A command run on a lifecycle event |
| Context window | Cửa sổ ngữ cảnh | Everything the model sees in one turn |
| Prompt caching | Bộ nhớ đệm prompt | Reusing a repeated prefix at lower cost |
| Dashboard | Đồng hồ taplo | A monitor that shows agents' state; it does not run them |
| MCP | MCP | Model Context Protocol: a standard way to connect tools and data |
| Skill | Kỹ năng | Packaged instructions loaded when relevant |
