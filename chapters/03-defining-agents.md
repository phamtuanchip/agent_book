# 3. Định nghĩa agent: các loại, fork hay mới, chạy ở đâu

**Trạng thái:** Nháp · **Mục tiêu:** người đọc viết được một định nghĩa agent, chọn giữa fork và mới, và chọn nơi
agent chạy.

> **Trong chiếc xe.** Trước chuyến đi bạn chọn thông số xe: xe nào (model), trang bị gì (công cụ), và sổ tay tài xế
> phải theo (system prompt). Xe tải giao hàng và xe cứu hộ đều là "xe", nhưng không ai cử xe cứu hộ đi giao hoa. Khi cử
> người đi làm việc vặt, bạn chọn giữa **người giao hàng** cầm một mảnh giấy ghi chú (mới) và **người phụ lái** đã đi
> cùng và nghe hết mọi chuyện (fork).

## Agent = prompt + công cụ + model (+ giới hạn)

Dù dùng harness nào, một định nghĩa agent cũng có bốn phần:

| Phần | Trả lời câu hỏi | Trong chiếc xe |
|---|---|---|
| System prompt | Bạn là ai, việc của bạn là gì, luật lệ là gì? | Sổ tay tài xế |
| Công cụ | Bạn được chạm vào gì? | Trang bị lắp trên xe này |
| Model (và effort) | Giỏi đến đâu, nhanh đến đâu, đắt đến đâu? | Tài xế nào, lái cẩn thận đến mức nào |
| Giới hạn | Đi bao xa, tiêu bao nhiêu? | Bộ giới hạn tốc độ, hạn mức thẻ xăng |

Ba harness của Claude lưu định nghĩa theo cách khác nhau:

| Harness | Định nghĩa nằm ở đâu |
|---|---|
| Claude Code | File Markdown có YAML frontmatter trong `.claude/agents/<name>.md` (dự án) hoặc `~/.claude/agents/` (người dùng) ([subagents](https://code.claude.com/docs/en/sub-agents)) |
| Agent SDK | Các đối tượng `AgentDefinition(...)` truyền vào `agents={...}`, hoặc chính các file Markdown đó ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)) |
| Managed Agents | Một đối tượng **agent** được lưu, có phiên bản, tham chiếu bằng ID ([overview](https://platform.claude.com/docs/en/managed-agents/overview)) |

## Một file agent hoàn chỉnh

Một agent review chỉ đọc cho Claude Code, `.claude/agents/reviewer.md`:

```markdown
---
name: reviewer
description: Reviews a diff for bugs, security problems and missing tests. Use after code changes, before a commit.
tools: Read, Glob, Grep
model: sonnet
effort: medium
maxTurns: 20
---

You review code changes. You never edit files.

1. Read the changed files and the tests next to them.
2. Report, in order of severity: bugs, security problems, missing tests, readability.
3. For each finding give the file, the line, what is wrong and a concrete fix.
4. If you find nothing serious, say so in one line. Do not invent problems.
```

Chỉ `name` và `description` là bắt buộc. Phần thân trở thành system prompt của subagent; subagent **không** nhận system
prompt riêng của Claude Code. Các trường hữu ích khác gồm `disallowedTools`, `permissionMode`, `skills`, `mcpServers`,
`hooks`, `memory`, `background` và `isolation: worktree` (xem tài liệu để có danh sách đầy đủ).

Prompt có thể viết bằng tiếng Việt; ở đây giữ tiếng Anh để khớp với ví dụ trong tài liệu chính thức.

`description` không phải tài liệu cho người đọc: đó là thứ model cha đọc để quyết định **khi nào** giao việc. Hãy viết
nó như một điều kiện kích hoạt ("Use after code changes, before a commit").

Cùng agent đó trong Agent SDK:

```python
from claude_agent_sdk import AgentDefinition, ClaudeAgentOptions

options = ClaudeAgentOptions(
    allowed_tools=["Read", "Glob", "Grep", "Agent"],   # "Agent" cho phép agent chính giao việc
    agents={
        "reviewer": AgentDefinition(
            description="Reviews a diff for bugs, security problems and missing tests.",
            prompt="You review code changes. You never edit files. ...",
            tools=["Read", "Glob", "Grep"],
            model="sonnet",
            maxTurns=20,
        )
    },
)
```

Để ý các tên camelCase `maxTurns`, `disallowedTools` và `mcpServers` trong `AgentDefinition` của Python: chúng khớp
với định dạng truyền đi ([SDK subagents](https://code.claude.com/docs/en/agent-sdk/subagents)).

## Các loại agent không giới hạn

- **Dựng sẵn** trong Claude Code: `general-purpose` (mọi công cụ), `Explore` (tìm kiếm nhanh, chỉ đọc), `Plan` (thiết
  kế cách làm, không sửa) và vài agent trợ giúp.
- **Agent của plugin**, đặt tên theo plugin (chương 6).
- **Agent của bạn**: bao nhiêu file hay `AgentDefinition` cũng được.

Khi trùng tên, vị trí có ưu tiên cao hơn thắng: cấu hình quản lý (tổ chức), rồi cờ `--agents`, rồi `.claude/agents/`
của dự án, rồi `~/.claude/agents/` của người dùng, rồi plugin. Trong SDK, `agents` khai báo bằng code ghi đè file cùng
tên.

## Mới hay fork

| | Subagent mới | Fork |
|---|---|---|
| Bắt đầu với | System prompt riêng + bản giao việc (+ CLAUDE.md của dự án) | Bản sao toàn bộ hội thoại của bên gọi |
| Cần bản giao việc tốt? | Có, mọi thứ nó cần phải nằm trong prompt | Không, nó đã biết câu chuyện |
| Chi phí ngữ cảnh mỗi lượt | Nhỏ | Lớn: toàn bộ lịch sử của cha, mỗi lượt |
| Hợp với | Việc vặt có phạm vi rõ: tìm kiếm, review, chạy test | Thử một phương án khác từ cùng điểm xuất phát; các nhánh "nếu như" |
| Trong chiếc xe | Người giao hàng cầm mảnh giấy | Người phụ lái đã nghe hết |

Ví dụ tính toán. Hội thoại cha có 60.000 token. Việc vặt mất 10 lượt và đọc khoảng 2.000 token mới mỗi lượt.

- **Mới**, với bản giao việc 1.500 token và system prompt 4.000 token: ngữ cảnh bắt đầu khoảng 5.500 và kết thúc khoảng
  25.500. Tổng đầu vào qua 10 lượt ≈ 10 × 5.500 + 2.000 × 45 = **145.000 token**.
- **Fork**: ngữ cảnh bắt đầu khoảng 60.000 và kết thúc khoảng 80.000. Tổng đầu vào ≈ 10 × 60.000 + 2.000 × 45 =
  **690.000 token**, gần gấp năm lần. Cache làm nhẹ bớt (phần đầu thừa hưởng được cache), nhưng giới hạn ngữ cảnh và
  kích thước mỗi lượt vẫn còn đó.

Quy tắc: **mặc định dùng mới**; chỉ fork khi chính lịch sử là đầu vào. Một fork không nên giao việc tiếp.

Trong SDK bạn có thể cấm fork bằng `disallowed_tools=["Agent(fork)"]`. Hook và các message trong luồng đều báo
`agent_type`, để màn hình theo dõi hiển thị được (chương 9).

## Agent chạy ở đâu (không phụ thuộc loại)

| Ở đâu | Mức cô lập | Khi nào |
|---|---|---|
| Cùng thư mục, chạy trước mặt | Không có: dùng chung file với bạn | Việc nhanh, tương tác |
| Cùng thư mục, chạy nền | Không có | Đọc lâu; bạn vẫn làm việc khác |
| Git worktree (`isolation: worktree`) | Bản checkout riêng của cùng repo | Sửa song song không được đụng nhau (chương 13) |
| Sandbox từ xa (session trên cloud, container, environment của Managed Agents) | Máy riêng | Việc không tin cậy, chạy lâu, không có người trông |

Trong chiếc xe: cùng một chiếc xe tải có thể chạy trên phố nhà bạn, trên một làn riêng, hoặc trong đường thử khép kín.

## Viết system prompt tốt cho agent

- **Vai trò và mục tiêu** trong một hai câu.
- **Các bước** agent thường phải theo, có đánh số.
- **Những luật quan trọng** (không bao giờ sửa, không bao giờ push), và với mọi thứ nguy hiểm, hãy áp đặt thêm ở một lớp
  cứng (chương 7): prompt là lời khuyên, không phải ổ khóa.
- **Thế nào là "xong"** và hình dạng của báo cáo cuối.
- **Làm gì khi bế tắc**: báo cáo và dừng, thay vì đoán.

Hướng dẫn của Anthropic về [context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
khuyên viết prompt ở "độ cao vừa phải": đủ cụ thể để dẫn đường, đủ khái quát để không cứng nhắc gắn chết logic dễ gãy.

## Thư viện agent khởi đầu

Thư mục [`code/agents`](../code/agents) có bốn agent mẫu. Chép chúng vào `.claude/agents/` của dự án (hoặc
`~/.claude/agents/` để dùng ở mọi dự án; định dạng file ở [tài liệu subagent](https://code.claude.com/docs/en/sub-agents)):

| Agent | Công cụ | Model | Vì sao như vậy |
|---|---|---|---|
| `reviewer` | `Read, Grep, Glob` | `sonnet` | Chỉ đọc: người review không sửa code; không có `Bash` nên không chạy được gì |
| `test-runner` | `Read, Grep, Glob, Bash` | `haiku` | Việc lặp lại, cần nhanh và rẻ; `maxTurns: 15` để không chạy mãi; chỉ báo cáo, không sửa |
| `doc-writer` | `Read, Grep, Glob, Edit, Write` | `sonnet` | Được sửa file, nhưng prompt giới hạn ở tài liệu và docstring |
| `researcher` | `Read, Grep, Glob, WebFetch, WebSearch` | `sonnet` | Đọc web, không sửa gì; mỗi khẳng định phải có nguồn |

Ba điều đáng học từ bốn file này:

- **`description` là câu lệnh điều phối.** Claude quyết định giao việc dựa trên đúng dòng này, nên nó nói rõ *làm gì*
  và *khi nào dùng* ("Use after code changes, before a commit").
- **Quyền là của file, không phải của lời hứa.** `reviewer` được dặn "không sửa file", nhưng điều thật sự ngăn nó sửa là
  danh sách `tools` không có `Edit`, `Write`, `Bash` ([chương 7](07-guardrails-and-security.md)).
- **Chọn model theo việc.** Chạy test là việc của máy nhỏ; review và viết cần máy lớn hơn
  ([chương 10](10-cost-control.md)).

**Đã kiểm tra.** Test [`code/tests/test_agents_and_skills.py`](../code/tests/test_agents_and_skills.py) đọc frontmatter
của từng file: tên khớp tên file, không có dấu `:`, mô tả đủ dài, công cụ thuộc danh sách đã biết, agent chỉ đọc không có
công cụ ghi. Khi viết sách, bốn file được chép vào một dự án trống và Claude Code 2.1.346 liệt kê cả bốn
(`doc-writer`, `researcher`, `reviewer`, `test-runner`) bên cạnh các agent có sẵn.

**Quản lý như code.** Định nghĩa agent là file văn bản: để nó trong repo, review thay đổi qua pull request như mọi
thay đổi khác, và chạy test frontmatter trong CI. Một dòng đổi `tools` là một thay đổi quyền, cần người duyệt
([chương 14](14-human-in-the-loop-and-governance.md)).

## Lỗi thường gặp

- **`description` mơ hồ**, khiến agent cha không bao giờ giao việc, hoặc giao mọi việc.
- **Vô tình thừa hưởng công cụ.** Bỏ trống `tools` nghĩa là subagent có mọi công cụ dành cho subagent.
- **Fork cho một việc vặt đơn giản**, trả tiền cho cả lịch sử ở mọi lượt.
- **Luật chỉ nằm trong prompt** cho những việc tuyệt đối không được xảy ra.

## Cần viết
