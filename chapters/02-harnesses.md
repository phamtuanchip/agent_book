# 2. Harness: bốn cách chạy vòng lặp

**Trạng thái:** Nháp · **Mục tiêu:** người đọc chọn được harness phù hợp cho một dự án, và chạy được agent đầu tiên
bằng Agent SDK.

> **Trong chiếc xe.** Model là tài xế; **harness** là động cơ, hộp số, phanh và bộ điều khiển biến quyết định của tài
> xế thành chuyển động. Hãng sản xuất (Anthropic) bán thứ này ở bốn mức độ hoàn thiện: riêng động cơ, động cơ kèm hộp
> số, khung gầm hoàn chỉnh chạy được để bạn lắp thân xe của mình lên, và dịch vụ cho thuê trong đó hãng sở hữu và vận
> hành xe giúp bạn. Claude Code là chiếc xe hoàn chỉnh của chính hãng.

## Harness làm gì

**Harness** (khung chạy agent) là chương trình bao quanh model. Nó:

- dựng ngữ cảnh và gửi cho model;
- chạy các công cụ mà model yêu cầu, sau khi kiểm tra quyền;
- quản lý ngữ cảnh khi nó dài ra (cache, nén);
- tạo subagent, kích hoạt hook, lưu và tiếp tục session;
- áp đặt giới hạn: số lượt, ngân sách, thời gian.

Claude Code là một harness có giao diện terminal. Vòng lặp bạn viết ở chương 1 là một harness tí hon.

## Bốn lựa chọn

| # | Lựa chọn | Bạn viết | Ai chạy (host) | Trong chiếc xe | Dùng khi |
|---|---|---|---|---|---|
| 1 | **Messages API**, vòng lặp tự viết (SDK `anthropic`) | Vòng lặp và mọi công cụ | Bạn | Riêng động cơ | Toàn quyền kiểm soát: duyệt tùy biến, ghi log hay chạy có điều kiện |
| 2 | **Tool Runner** (`client.beta.messages.tool_runner`, beta) | Chỉ các hàm công cụ | Bạn | Động cơ + hộp số | Công cụ của riêng bạn, không cần viết vòng lặp |
| 3 | **Claude Agent SDK** (`claude-agent-sdk` / `@anthropic-ai/claude-agent-sdk`) | Một prompt + các tùy chọn | Bạn | Khung gầm chạy được | Toàn bộ harness của Claude Code bên trong chương trình hoặc dịch vụ của bạn |
| 4 | **Managed Agents** (beta, REST + SDK) | Cấu hình agent + kết quả công cụ của bạn | Anthropic (vòng lặp + sandbox) | Thuê xe kèm tài xế | Không phải host gì; agent được lưu và có phiên bản; session chạy lâu; chạy theo lịch |

Nguồn: [Agent SDK overview](https://code.claude.com/docs/en/agent-sdk/overview),
[Managed Agents overview](https://platform.claude.com/docs/en/managed-agents/overview),
[tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview).

**Tool Runner không phải là Agent SDK.** Tool Runner là một tiện ích mỏng trong SDK API thông thường: nó lặp qua các
công cụ do *bạn* định nghĩa và không có công cụ dựng sẵn, không có hệ thống file, không có sandbox. Agent SDK là Claude
Code dưới dạng thư viện, có công cụ dựng sẵn, quyền, session, hook, subagent và MCP. Cả hai đều *chỉ là harness*: bạn
tự host chúng.

## Cây quyết định

```text
Bạn có muốn tự chạy server hay container cho agent không?
├─ Không → Managed Agents (beta). Kiểm tra yêu cầu lưu giữ dữ liệu trước: nó có trạng thái và,
│          tại thời điểm viết, không đủ điều kiện Zero Data Retention hay HIPAA.
└─ Có    → Agent có cần file, shell, tìm kiếm code hay web không?
           ├─ Có    → Claude Agent SDK
           └─ Không → Bạn có cần can thiệp giữa các lượt (duyệt, ghi log riêng, rẽ nhánh) không?
                      ├─ Có    → Vòng lặp tự viết với Messages API
                      └─ Không → Tool Runner
```

Với một **nền tảng agent** (chương 18-19), câu trả lời thường gặp là: Agent SDK cho các khoang xưởng, bao quanh bởi bộ
điều phối, chính sách và sổ cái của riêng bạn, và Managed Agents như một "loại khoang" thứ hai khi bạn không muốn tự
host sandbox.

## Cùng một việc trên bốn harness

Việc của chương 1: "trong `chapters/` có những file Markdown nào?". Bốn cách làm, đặt cạnh nhau:

| | 1. Vòng lặp tự viết | 2. Tool Runner (beta) | 3. Agent SDK | 4. Managed Agents (beta) |
|---|---|---|---|---|
| File | [`manual_loop.py`](../code/examples/manual_loop.py) | [`tool_runner_loop.py`](../code/examples/tool_runner_loop.py) | [`sdk_first_agent.py`](../code/examples/sdk_first_agent.py) | [`managed_runner.py`](../code/garage/managed_runner.py) |
| Số dòng (gồm chú thích) | 107 | 56 | 60 | 81 |
| Công cụ `list_files` | Bạn viết schema JSON và hàm | Bạn viết hàm; schema sinh từ docstring | **Không viết**: dùng `Glob` có sẵn | Không viết: bộ công cụ `agent_toolset_20260401` có `glob` |
| Vòng lặp | Bạn viết | Runner | SDK | Máy chủ của Anthropic |
| Hàng rào "không ra khỏi thư mục" | Trong hàm của bạn | Trong hàm của bạn | `cwd` + quyền của SDK, thêm hook nếu cần | Sandbox của Anthropic |
| Chạy ở đâu | Máy của bạn | Máy của bạn | Máy của bạn (tiến trình Claude Code) | Sandbox của Anthropic |

Số đo thật cho cách 3 (2026-12-13; công cụ chỉ có `Glob`, `effort="low"`):

| Model | Lượt | Token đầu vào | Token đầu ra | Chi phí | Kết quả |
|---|---|---|---|---|---|
| `opus` | 2 | 3.414 | 242 | $0,0206 | 23 file, đúng |
| `haiku` | 2 | 3.517 | 423 | $0,0008 | 23 file, đúng |

Cùng một việc, cùng số lượt, chi phí chênh khoảng **25 lần** chỉ vì model. Với việc liệt kê file, model nhỏ là đủ; chương
10 bàn chuyện chọn model theo việc.

Cách 1, 2 và 4 cần API key nên **chưa chạy được** trong môi trường viết sách (chỉ có test offline cho phần công cụ và
runner). Khi chạy, hãy ghi số lượt, token và chi phí vào cùng bảng; dự đoán hợp lý là cách 1 và 2 có ngữ cảnh nhỏ nhất
(chỉ một công cụ, system prompt ngắn), còn cách 3 và 4 mang theo system prompt và bộ công cụ của harness, đổi lại là có
sẵn mọi thứ. Đừng tin dự đoán này cho tới khi bạn đo.

Bài học: số dòng code không khác nhau nhiều; thứ khác nhau là **ai giữ hàng rào** và **xe chạy ở đâu**. Đó cũng là hai
câu hỏi đầu tiên của cây quyết định ở trên.

## Claude Agent SDK

Theo trang tổng quan chính thức, Agent SDK cho bạn "the same tools, agent loop, and context management that power
Claude Code, programmable in Python and TypeScript" (cùng công cụ, vòng lặp agent và quản lý ngữ cảnh như Claude Code,
lập trình được bằng Python và TypeScript). Nó chạy binary Claude Code như một tiến trình con, sở hữu một shell, một
thư mục làm việc và các file session ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).

Những gì nó mang lại ([overview](https://code.claude.com/docs/en/agent-sdk/overview),
[agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)):

| Khả năng | Là gì |
|---|---|
| Công cụ dựng sẵn | `Read`, `Edit`, `Write`, `Glob`, `Grep`, `Bash`, `WebSearch`, `WebFetch`, `ToolSearch`, `Agent`, `Skill`, `AskUserQuestion`, các công cụ task |
| Quyền | `allowed_tools`, `disallowed_tools`, `permission_mode`, callback `can_use_tool` |
| Giới hạn | `max_turns`, `max_budget_usd` (tính cả chi tiêu của subagent), `effort` |
| Hook | Callback Python/TypeScript cho `PreToolUse`, `PostToolUse`, `Stop`, `SubagentStart`/`SubagentStop`, `PreCompact` và nhiều sự kiện khác |
| Subagent | `agents={...}` với `AgentDefinition` |
| MCP | MCP server bên ngoài, hoặc công cụ chạy trong tiến trình với `@tool` + `create_sdk_mcp_server` |
| Session | Tiếp tục hoặc rẽ nhánh theo `session_id`; bộ chuyển đổi `SessionStore` để không giữ bản ghi trên đĩa cục bộ |

### Dòng message

`query(prompt=..., options=...)` lần lượt trả ra các message khi vòng lặp chạy:

- `SystemMessage` với subtype `init` (thông tin session), `compact_boundary` sau khi nén, và các loại khác;
- `AssistantMessage`, mỗi khối nội dung một message (văn bản hoặc tool call);
- `UserMessage`, mang kết quả công cụ về cho model;
- `ResultMessage` ở cuối, với `subtype` (`success`, `error_max_turns`, `error_max_budget_usd`,
  `error_during_execution`, …), `result`, `total_cost_usd`, `usage`, `num_turns` và `session_id`.

Một lần gọi `query()` đơn **ném ngoại lệ sau khi trả ra một kết quả lỗi**, nên hãy bọc vòng lặp trong `try` nếu chương
trình của bạn phải chạy tiếp.

### Agent đầu tiên

[`code/examples/sdk_first_agent.py`](../code/examples/sdk_first_agent.py), chỉ đọc, có giới hạn:

```python
from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage,
                              TextBlock, ToolUseBlock, query)

options = ClaudeAgentOptions(
    tools=["Read", "Glob", "Grep"],          # mức "có sẵn": các công cụ dựng sẵn duy nhất model thấy
    allowed_tools=["Read", "Glob", "Grep"],  # mức "quyền": chạy mà không cần hỏi
    permission_mode="dontAsk",               # mọi thứ khác cần hỏi đều bị từ chối
    max_turns=15,                            # bộ giới hạn tốc độ
    max_budget_usd=0.50,                     # trần tiền xăng cho cả chuyến
    effort="low",                            # việc đọc không cần suy luận nhiều
)

async for message in query(prompt="Summarize what this repository is about", options=options):
    if isinstance(message, AssistantMessage):
        for block in message.content:
            if isinstance(block, ToolUseBlock):
                print(f"[tool] {block.name} {block.input}")
    elif isinstance(message, ResultMessage):
        print(message.subtype, message.result, message.total_cost_usd)
```

Hai lớp kiểm soát rất dễ nhầm ([custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)):

- **Có sẵn** (`tools`): model có thể nhìn thấy những công cụ nào.
- **Quyền** (`allowed_tools`, `disallowed_tools`, `permission_mode`): lời gọi nào được chạy mà không cần hỏi.

Liệt kê một công cụ trong `allowed_tools` không loại bỏ các công cụ khác; nó chỉ duyệt trước. Muốn agent thật sự chỉ
đọc, hãy giới hạn `tools` *và* chọn chế độ quyền từ chối mọi thứ cần hỏi.

### Chạy thật: agent đầu tiên

[`code/examples/sdk_first_agent.py`](../code/examples/sdk_first_agent.py) là một agent chỉ đọc (`Read`, `Glob`,
`Grep`, `permission_mode="dontAsk"`, `max_turns=15`, `max_budget_usd=0.50`, `effort="low"`). Kết quả thật khi viết
sách, hỏi về chính repo này:

```text
$ python code/examples/sdk_first_agent.py "Summarize what this repository is about in 3 sentences"
  [tool] Read {'file_path': '/home/user/agent_book/README.md', 'limit': 40}
  [text] This repository is "Claude Agent Development" (*Phát triển Agent với Claude*), a public, hands-on book ...
result: success, turns: 2
...
cost: $0.0622
```

Hai lượt: lượt 1 model gọi `Read` (chỉ 40 dòng đầu, vì nó tự chọn `limit`), lượt 2 trả lời. Toàn bộ vòng lặp ở
[chương 1](01-the-agent-loop.md) (gửi, gọi tool, gửi lại kết quả, trả lời) do SDK lo. Đây là một lần chạy thử cá nhân;
sản phẩm bạn xây cho người khác phải dùng xác thực bằng API key như mục dưới.

### Xác thực, giấy phép và thương hiệu

- Dùng xác thực bằng API key (hoặc của nhà cung cấp cloud) cho mọi thứ bạn xây trên SDK. Trang tổng quan nói rằng,
  trừ khi đã được chấp thuận trước, Anthropic không cho phép nhà phát triển bên thứ ba cung cấp đăng nhập claude.ai
  hoặc hạn mức của claude.ai cho sản phẩm của họ ([overview](https://code.claude.com/docs/en/agent-sdk/overview)).
- Việc sử dụng tuân theo Điều khoản dịch vụ thương mại (Commercial Terms of Service) của Anthropic.
- Thương hiệu: sản phẩm của bạn có thể ghi "Powered by Claude" nhưng không được tự giới thiệu là Claude Code.

Trong chiếc xe: đại lý được nói "dùng động cơ Claude"; không được sơn logo của hãng lên chiếc xe tự làm.

## Managed Agents trong một đoạn

Managed Agents (header beta `managed-agents-2026-04-01`) xoay quanh bốn đối tượng: **agent** (model, system prompt,
công cụ, MCP server, skill), **environment** (nơi session chạy: sandbox trên cloud do Anthropic quản lý hoặc sandbox
bạn tự host), **session** (một phiên bản đang chạy làm một việc) và **event** (các message giữa ứng dụng của bạn và
agent, truyền qua server-sent events). Agent được tạo một lần và tham chiếu bằng ID; session giữ lịch sử phía máy chủ
cho tới khi bạn xóa ([overview](https://platform.claude.com/docs/en/managed-agents/overview)). Trong chiếc xe: bạn
đăng ký thông số xe với công ty cho thuê một lần, sau đó gọi điện đặt chuyến.

## Lỗi thường gặp

- **Mua khung gầm ô tô cho một chiếc xe máy.** Một lần phân loại đơn lẻ không cần Agent SDK.
- **Nhầm giữa "có sẵn" và "quyền"** (ở trên). Hãy test để chắc một công cụ bị cấm thật sự bị từ chối.
- **Quên rằng SDK có trạng thái.** Session, file làm việc và bản ghi nằm trên đĩa cục bộ của tiến trình đã chạy chúng,
  trừ khi bạn thêm `SessionStore` và chỗ lưu file làm việc (chương 11).
- **Xây sản phẩm trên đăng nhập gói claude.ai.** Hãy dùng thông tin xác thực API cho sản phẩm.

## Cần viết
- Số đo thật của cách 1, 2 và 4 trong bảng "Cùng một việc trên bốn harness" (cần API key).
- Quickstart Managed Agents bằng Python, chép từ quickstart chính thức.
