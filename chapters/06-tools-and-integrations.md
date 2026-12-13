# 6. Công cụ và tích hợp: tool có sẵn, MCP, skill, plugin

**Trạng thái:** Nháp · **Mục tiêu:** người đọc cho mỗi agent đúng những công cụ nó cần, không hơn, và biết khi nào nên
xây MCP server, công cụ tự viết hay skill.

> **Trong chiếc xe.** Công cụ là bộ điều khiển và phụ kiện: vô lăng, bàn đạp, gạt mưa, GPS, móc kéo rơ-moóc. Xe tải
> giao hàng cần móc kéo; xe buýt trường học thì không. **MCP** là ổ cắm chuẩn: phụ kiện nào làm theo chuẩn cũng cắm
> được vào mọi xe có ổ đó, bất kể ai làm ra cái nào. **Plugin** là một bộ phụ kiện trong catalogue: linh kiện, đồ gá và
> sách hướng dẫn trong một hộp.

## Các loại công cụ

| Loại | Ai chạy | Ví dụ |
|---|---|---|
| **Công cụ dựng sẵn của harness** | Harness, trên máy hoặc sandbox của bạn | `Read`, `Edit`, `Write`, `Glob`, `Grep`, `Bash`, `WebSearch`, `WebFetch`, `Agent`, `Skill` ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)) |
| **Công cụ tự viết** | Code của bạn | Một hàm tra cứu đơn hàng, một công cụ SDK MCP chạy trong tiến trình |
| **Công cụ MCP** | Một MCP server (tiến trình cục bộ hoặc URL từ xa) | GitHub, cơ sở dữ liệu, hệ thống ticket |
| **Server tool** (Messages API) | Hạ tầng của Anthropic | Tìm kiếm web, tải trang web, chạy code ([tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview)) |

## MCP: ổ cắm chuẩn

**Model Context Protocol** là một chuẩn mở, do Anthropic giới thiệu năm 2024, để kết nối model với công cụ và dữ liệu
([thông báo](https://www.anthropic.com/news/model-context-protocol),
[đặc tả](https://modelcontextprotocol.io/specification/2025-06-18)). Một MCP server cung cấp công cụ (và resource,
prompt); bất kỳ MCP client nào, dù là Claude Code, Agent SDK, Managed Agents hay agent của hãng khác, đều dùng được.

Vì sao điều này quan trọng với một nền tảng: công cụ đặt sau MCP thì **mang đi được**. Bạn viết phần tích hợp "đơn
hàng" một lần và mọi harness, của Claude hay của hãng khác (chương 17), đều cắm vào được. Đó là một trong những trụ
cột của nền tảng độc lập (chương 18).

Tên công cụ từ MCP server có dạng `mcp__<server>__<tool>` trong Claude Code và SDK; bạn dùng đúng tên đó để cho phép
hay cấm ([SDK MCP](https://code.claude.com/docs/en/agent-sdk/mcp)).

## Một công cụ tự viết trong Agent SDK

SDK chạy các công cụ nhỏ **ngay trong tiến trình** như một MCP server, nên bạn không cần một chương trình riêng
([custom tools](https://code.claude.com/docs/en/agent-sdk/custom-tools)):

```python
from typing import Any
from claude_agent_sdk import ClaudeAgentOptions, ToolAnnotations, create_sdk_mcp_server, query, tool

ORDERS = {"A-1001": "shipped", "A-1002": "packing"}   # thay cho cơ sở dữ liệu của bạn

@tool(
    "order_status",
    "Look up the status of one order by its id, e.g. A-1001.",
    {"order_id": str},
    annotations=ToolAnnotations(readOnlyHint=True),   # chỉ đọc: có thể chạy song song
)
async def order_status(args: dict[str, Any]) -> dict[str, Any]:
    status = ORDERS.get(args["order_id"])
    if status is None:
        return {"content": [{"type": "text", "text": f"No order {args['order_id']}."}], "is_error": True}
    return {"content": [{"type": "text", "text": f"{args['order_id']}: {status}"}]}

shop = create_sdk_mcp_server(name="shop", version="1.0.0", tools=[order_status])

options = ClaudeAgentOptions(
    mcp_servers={"shop": shop},
    tools=[],                                   # không có công cụ dựng sẵn nào
    allowed_tools=["mcp__shop__order_status"],  # chỉ duyệt trước đúng công cụ này
)
# async for message in query(prompt="Where is order A-1002?", options=options): ...
```

Những điều tài liệu nhấn mạnh:

- Lỗi trong handler không dừng vòng lặp; hãy trả `is_error: True` kèm thông điệp mà model có thể dựa vào để xử lý.
- Annotation (`readOnlyHint`, `destructiveHint`, …) là **gợi ý, không phải cưỡng chế**. Hãy giữ chúng đúng sự thật.
- Tool search bật mặc định cho công cụ SDK MCP: model thấy tên và nạp schema đầy đủ khi cần, giúp ngữ cảnh nhỏ gọn khi
  có nhiều công cụ.

### Đo thật: 60 công cụ trong ngữ cảnh

Ví von: một bảng điều khiển có 60 nút, mỗi nút kèm một trang hướng dẫn. Tài xế chỉ cần một nút, nhưng mỗi lần liếc
xuống bảng lại phải đọc lướt cả 60 trang.

[`code/examples/tool_search_ab.py`](../code/examples/tool_search_ab.py) tạo một SDK MCP server có 60 công cụ (10 lĩnh
vực × 6 hành động, mỗi công cụ một mô tả và schema 6 trường). Câu hỏi chỉ cần `get_shipping`. Chạy ngày 2026-12-13,
model `haiku`:

| Cấu hình | Gọi `ToolSearch`? | Lượt | Token đầu vào (gồm cache) | Chi phí |
|---|---|---|---|---|
| Chỉ 6 công cụ của lĩnh vực shipping | Không | 2 | 6.168 | $0,0002 |
| 60 công cụ, `ENABLE_TOOL_SEARCH=true` | **Không** | 2 | 39.998 | $0,0006 |
| 60 công cụ, `ENABLE_TOOL_SEARCH=false` | Không | 2 | 39.762 | $0,0006 |

Đọc bảng:

- **54 công cụ thừa tốn khoảng 17.000 token mỗi lượt**, gửi lại ở mọi lượt, dù không được dùng. Chạy lại với `sonnet`
  cho cùng hình dạng (39.882 và 39.696 token).
- Tool search **không bật** trong môi trường viết sách: không có lần gọi `ToolSearch` nào và số token như nhau ở cả hai
  cấu hình. Tài liệu nói tool search mặc định bật, nhưng có ngoại lệ (một số model, một số kênh như Microsoft Foundry
  trên Azure, gateway từ chối, cấu hình HIPAA, `CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS`)
  ([tool search](https://code.claude.com/docs/en/agent-sdk/tool-search)). Vì vậy phần "sau khi bật tool search" **chưa
  đo được**; script in cột "ToolSearch call" để bạn biết ngay nó có hoạt động trong hệ thống của bạn không.
- Bài học thực dụng, đúng dù tool search có bật hay không: **đừng cắm cả 60 công cụ cho một agent chỉ cần 6**. Danh mục
  agent (chương 19) nên cho mỗi agent đúng bộ công cụ của việc nó làm; đó là cách chắc chắn nhất để giữ cabin gọn. Tool
  search là lưới an toàn cho trường hợp bộ công cụ lớn thật sự cần thiết.

## Một MCP server độc lập (stdio)

MCP server là một chương trình riêng nói chuyện với client qua giao thức MCP. Với kiểu **stdio**, client tự khởi động
server như một tiến trình con và trao đổi qua stdin/stdout; không có cổng mạng nào được mở.
[`code/mcp_server/watchtower_mcp.py`](../code/mcp_server/watchtower_mcp.py) đưa dashboard ở
[chương 16](16-practice-project-ai-orchestration.md) thành hai tool chỉ đọc, viết bằng [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk):

```python
from mcp.server import MCPServer

mcp = MCPServer("watchtower")

@mcp.tool()
def sessions(limit: int = 10) -> list[dict]:
    """Agent sessions seen by the observer hook, most recent first: state (running, waiting, idle, ended), ..."""
    ...

if __name__ == "__main__":
    mcp.run()          # stdio
```

Kiểu dữ liệu của tham số (`limit: int`) chính là schema; docstring chính là mô tả mà model đọc để quyết định khi nào
gọi tool. Cùng một server dùng được ở mọi nơi nói MCP:

```bash
# Claude Code
claude mcp add watchtower -- python3 /path/to/code/mcp_server/watchtower_mcp.py
```

```python
# Claude Agent SDK
options = ClaudeAgentOptions(
    mcp_servers={"watchtower": {"command": "python3", "args": ["/path/to/code/mcp_server/watchtower_mcp.py"]}},
    allowed_tools=["mcp__watchtower__sessions", "mcp__watchtower__token_usage"],
)
```

Tên tool phía Claude có dạng `mcp__<server>__<tool>`; cho phép từng tool theo tên thay vì cả server là quyền tối
thiểu ([chương 7](07-guardrails-and-security.md)).

**Đã kiểm tra.** Test [`code/tests/test_mcp_server.py`](../code/tests/test_mcp_server.py) khởi động server qua stdio
bằng client của cùng SDK (mcp 2.3.0), liệt kê tool và gọi cả hai. Khi viết sách, server được nạp vào Claude Code
2.1.346 bằng `--mcp-config` (trạng thái `connected`); với câu hỏi "Session nào đang chờ tôi?", Claude gọi
`mcp__watchtower__sessions` và trả lời đúng session đang ở trạng thái chờ trong dữ liệu mẫu.

## Viết công cụ để model dùng tốt

Theo bài [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) của
Anthropic:

- **Ít công cụ hơn, mức cao hơn.** `schedule_meeting` tốt hơn `list_users` + `list_events` + `create_event` khi đó
  chính là nhiệm vụ.
- **Tên và mô tả rõ ràng**, viết như cho một đồng nghiệp mới: nó làm gì, khi nào dùng, tham số nghĩa là gì, một giá trị
  ví dụ.
- **Output có ý nghĩa**: tên thay vì ID khó hiểu, tùy chọn `concise`/`detailed`, phân trang và cắt bớt kèm ghi chú nói
  rõ đã cắt.
- **Lỗi có ích**: "No order A-1009. Order ids look like A-1001." tốt hơn `KeyError`.
- **Đánh giá công cụ bằng nhiệm vụ thật** và đọc bản ghi để thấy model bối rối ở đâu (chương 12).

## Skill, agent, command, plugin

| | Là gì | Nằm ở | Trong chiếc xe |
|---|---|---|---|
| **Skill** | Kiến thức và các bước được nạp vào agent **hiện tại** khi liên quan | `.claude/skills/<name>/SKILL.md` | Sách hướng dẫn trong hộc găng tay |
| **Agent** | Một **thợ riêng** với ngữ cảnh, công cụ và model riêng | `.claude/agents/<name>.md` | Chiếc xe thứ hai |
| **Command** | Lối tắt người dùng gõ (`/review`) | `.claude/commands/` hoặc một skill | Nút bấm trên táp-lô |
| **Plugin** | Một gói gồm skill, agent, command, hook và MCP server, cài từ marketplace ([plugins](https://code.claude.com/docs/en/plugins/overview)) | Một repo plugin | Bộ phụ kiện |

Chọn giữa chúng:

- Model cần **kiến thức cách làm** (chúng ta viết migration thế nào) → skill.
- Công việc cần **cô lập** (ngữ cảnh riêng, ít công cụ hơn, model khác) → agent.
- Model cần **chạm tới một hệ thống** (cơ sở dữ liệu, hệ thống ticket) → MCP server hoặc công cụ tự viết.
- Bạn muốn **phát hành tất cả cho một nhóm** → plugin.

## MCP server hay skill?

| Câu hỏi | MCP server | Skill |
|---|---|---|
| Nó có gọi hệ thống bên ngoài bằng thông tin xác thực không? | Có: giữ thông tin xác thực trong server | Không |
| Nó có phải chạy được trong agent của hãng khác không? | Có, MCP là một chuẩn | Một phần: định dạng Agent Skills đã công bố, nhưng mức hỗ trợ khác nhau |
| Nó chủ yếu là chỉ dẫn và script nhỏ? | Quá cồng kềnh | Có |
| Nó có cần kiểm tra đầu vào chặt và kiểm toán? | Có, code có schema | Script làm được, nhưng kém tự nhiên hơn |

## Quyền tối thiểu theo vai trò

| Vai trò | Công cụ | Không được |
|---|---|---|
| Người nghiên cứu / đọc | `Read`, `Glob`, `Grep`, `WebSearch`, `WebFetch` | `Edit`, `Write`, `Bash` |
| Người review | `Read`, `Glob`, `Grep` | mọi thứ có ghi |
| Người chạy test | `Bash` giới hạn ở lệnh test (`Bash(npm test *)`), `Read`, `Grep` | `Edit`, `Write` |
| Người viết code | `Read`, `Glob`, `Grep`, `Edit`, `Write`, `Bash` trong sandbox | công cụ deploy, thông tin xác thực production |
| Trợ lý trực tiếp với khách hàng | Chỉ công cụ MCP của bạn (`tools=[]` cho phần dựng sẵn) | shell, file |

Mỗi công cụ thêm vào là thêm ngữ cảnh, thêm lựa chọn cho model, và thêm bề mặt tấn công (chương 7).

## Lỗi thường gặp

- **Cho mọi agent mọi công cụ** vì như thế dễ hơn.
- **Lớp bọc mỏng quanh API thô**, buộc model gọi mười lần và tự xoay xở với các ID.
- **Khóa bí mật trong tham số công cụ hoặc prompt.** Giữ chúng trong MCP server hoặc sau một proxy tự gắn thông tin xác
  thực.
- **Tin vào output của công cụ.** Văn bản công cụ trả về (một trang web, một ticket) có thể mang chỉ dẫn bị cài vào
  (chương 7).

## Cần viết
- Đo lại bảng trên ở một môi trường có tool search hoạt động (thấy lần gọi `ToolSearch`), để có cột "sau".
