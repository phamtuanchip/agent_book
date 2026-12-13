# 18. Thiết kế nền tảng agent độc lập

**Trạng thái:** Nháp · **Mục tiêu:** người đọc vẽ được kiến trúc của một nền tảng agent phục vụ nhiều người dùng, giải
thích được mọi thành phần bằng hình ảnh đại lý ô tô, và giữ nền tảng độc lập với bất kỳ hãng nào.

> **Trong chiếc xe.** Anthropic là hãng sản xuất: làm động cơ (model) và khung gầm (Agent SDK), có dịch vụ cho thuê
> (Managed Agents) và bán xe của chính hãng (Claude Code). Một **nền tảng agent** là **đại lý**: có phòng trưng bày xe,
> quầy bán hàng nhận đặt chuyến, phòng đăng ký, xưởng dịch vụ với các khoang sửa chữa, nhà cung cấp phụ tùng, bàn điều
> phối đội xe với bản đồ mọi chiếc xe, phòng kế toán, và làn đăng kiểm. Một đại lý **độc lập** bán và bảo dưỡng nhiều
> thương hiệu, và khách hàng ký hợp đồng với đại lý.

## "Nền tảng agent" ở đây nghĩa là gì

Một dịch vụ cho phép **người khác** (người dùng, nhóm hay khách hàng của bạn) chạy agent cho công việc của họ, an toàn,
có giới hạn, có sổ sách và hóa đơn, mà không phải ai cũng tự xây harness. Ví dụ: một dịch vụ nội bộ "agent cho mọi
nhóm", một tính năng sản phẩm ("sửa build đang lỗi này"), một trợ lý hỗ trợ khách hàng có công cụ, một dịch vụ nghiên
cứu.

Nó **không phải**: một model mới, hay một harness mới viết từ đầu. Đó là việc của hãng sản xuất. Đại lý mua động cơ và
khung gầm rồi thêm mọi thứ xung quanh.

**Độc lập** nghĩa là ba điều:

1. **Hợp đồng của bạn**: API, mô hình job, schema sự kiện và đặc tả agent của bạn không để lộ kiểu dữ liệu của một hãng.
2. **Sổ sách của bạn**: job, sự kiện, chi phí, bản ghi và artifact do bạn lưu, theo định dạng mở.
3. **Động cơ thay được**: một harness hay nhà cung cấp model mới là một bộ chuyển đổi, không phải viết lại.

Độc lập không có nghĩa là không dùng hãng nào. Nó nghĩa là bạn có thể đổi ý.

## Bản đồ đại lý

| Thành phần nền tảng | Đại lý | Trách nhiệm | Xây từ |
|---|---|---|---|
| **Gateway** (API + giao diện) | Quầy lễ tân | Xác thực người dùng, gắn họ với tenant, nhận job, hiển thị kết quả | Identity proxy hoặc OAuth; ứng dụng web của bạn |
| **Danh mục (catalogue)** | Phòng trưng bày | Đặc tả agent có phiên bản: prompt, công cụ, model, giới hạn; skill; ai được dùng cái gì | File trong git (chương 14) |
| **Bộ điều phối (dispatcher)** | Quầy bán hàng và đặt chỗ | Kiểm tra job, kiểm tra ngân sách và quota, xếp hàng, chọn khoang, thử lại, hủy | Hàng đợi + worker (chương 19) |
| **Runner** | Các khoang xưởng | Chạy một agent cho một job trong một sandbox qua một bộ chuyển đổi harness | Agent SDK trong container; Managed Agents; Messages API |
| **Sandbox** | Tường ngăn các khoang | Hệ thống file cô lập, giới hạn CPU/RAM, allowlist mạng ra | Container, gVisor, Firecracker, nhà cung cấp sandbox |
| **Cổng công cụ** | Quầy phụ tùng và phụ kiện | MCP server cho các hệ thống của công ty, phân quyền theo tenant | MCP server (chương 6) |
| **Proxy thông tin xác thực** | Tủ chìa khóa | Gắn khóa bí mật vào yêu cầu đi ra; agent không bao giờ giữ chúng | Proxy mạng ra có tra cứu khóa |
| **Bộ chính sách** | Quy chế + khóa liên động | Allowlist công cụ, luật PreToolUse, yêu cầu duyệt, theo tenant | Hook + tùy chọn quyền (chương 7, 8) |
| **Sổ cái (ledger)** | Sổ nhật ký và kế toán | Job, sự kiện, chi phí, ngân sách, kiểm toán | Cơ sở dữ liệu + log sự kiện (chương 9) |
| **Kho session và artifact** | Phòng lưu hồ sơ | Bản ghi (tiếp tục, kiểm toán), kết quả (bản vá, báo cáo) | Bộ chuyển đổi `SessionStore`, object storage, git |
| **Quan sát** | Bản đồ đội xe và táp-lô | Trạng thái trực tiếp, vết, số liệu, cảnh báo | OpenTelemetry + dashboard của bạn |
| **Làn eval** | Làn đăng kiểm | Eval guardrail và eval agent trước khi phát hành (chương 12) | Job CI |
| **Quản trị (admin)** | Văn phòng giám đốc | Tenant, ngân sách, nút dừng khẩn, duyệt danh mục | Giao diện quản trị của bạn |

### Kiến trúc tổng quan (góc nhìn phân tầng)

![Kiến trúc tổng quan: kênh sử dụng, nền tảng, môi trường chạy agent, nhà cung cấp](../assets/agent-architecture.png)

Bốn tầng, phụ thuộc chỉ đi xuống: **kênh sử dụng** → **nền tảng** (phần bạn xây) → **môi trường chạy agent**
(runner + harness) → **nhà cung cấp**. Mỗi ranh giới là một giao diện có tên: HTTPS/SSE ở trên, giao diện `Runner` ở
giữa, Messages API · MCP · OpenTelemetry ở dưới. Tầng nền tảng không bao giờ gọi tên một hãng; chỉ các runner làm vậy.

### Thiết kế chi tiết (góc nhìn thành phần và triển khai)

![Thiết kế chi tiết của nền tảng agent độc lập](../assets/platform-detail.png)

Sơ đồ chi tiết chia thành phần theo **vùng tin cậy**, cũng là ranh giới triển khai:

| Vùng | Chứa | Luật |
|---|---|---|
| **Biên** | Nhà cung cấp định danh, API Gateway, giao diện web, dịch vụ thông báo | Công khai, không giữ trạng thái; mọi yêu cầu được gắn tenant ở đây |
| **Mặt phẳng điều khiển** | Danh mục, bộ chính sách, bộ điều phối, hạn mức, quản trị, dịch vụ eval | Không gọi model, không chạy code lạ; nhân bản ngang được |
| **Tầng worker** | Tiến trình worker; **sandbox mỗi job** gồm runner, harness, hook, công cụ cục bộ, thư mục làm việc | Chạy việc không tin cậy; không giữ khóa bí mật; nói chuyện với mặt phẳng điều khiển chỉ qua hàng đợi và sổ cái |
| **Mạng ra** | Proxy mạng ra + khóa, kho khóa bí mật, cổng công cụ MCP | Lối ra duy nhất; allowlist host; gắn thông tin xác thực |
| **Tầng dữ liệu** | Hàng đợi, sổ cái, kho session, kho artifact, kho cấu hình, hệ thống quan sát | Nguồn sự thật; sao lưu; phân vùng theo tenant |

Chữ vàng trên sơ đồ là module tương ứng trong [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage).
Mã nguồn sơ đồ là `assets/platform-detail.html` (một file, hai ngôn ngữ).

## Các hợp đồng giữ cho bạn độc lập

Mọi thứ phía trên các runner đều nói bằng kiểu dữ liệu **của bạn**. Một bộ tối thiểu, như trong
[`code/garage/contracts.py`](../code/garage/contracts.py):

```python
@dataclass(frozen=True)
class AgentSpec:            # một chiếc xe trong phòng trưng bày
    name: str
    description: str
    prompt: str
    tools: tuple[str, ...]  # tên công cụ của nền tảng, mỗi bộ chuyển đổi tự ánh xạ
    model: str
    max_turns: int
    max_budget_usd: float
    effort: str

@dataclass
class Job:                  # một chuyến đã đặt
    id: str; tenant: str; agent: str; prompt: str; status: str

@dataclass
class RunResult:            # những gì khoang xưởng trả về
    ok: bool; text: str; cost_usd: float; turns: int; session_id: str | None; error: str | None

class Runner(Protocol):     # bất kỳ khoang xưởng nào
    async def run(self, spec: AgentSpec, prompt: str, workdir: str, emit) -> RunResult: ...
```

Luật cho các hợp đồng này:

- **Không import thư viện của hãng** trong phần lõi. Claude Agent SDK chỉ được import bên trong `ClaudeSDKRunner`.
- **Tên công cụ của nền tảng** (`Read`, `Bash`, `orders.lookup`) được bộ chuyển đổi ánh xạ sang tên của từng harness.
- **Sự kiện** dùng schema của bạn (chương 9); bộ chuyển đổi dịch message và hook của harness sang đó.
- **Tên model** nằm trong đặc tả agent và được kiểm tra theo những gì mỗi bộ chuyển đổi hỗ trợ.

## Định dạng mang đi được

| Mối quan tâm | Lựa chọn mang đi được | Vì sao |
|---|---|---|
| Công cụ | **MCP** | Agent của Claude, OpenAI, GitHub Copilot và Google đều hỗ trợ (chương 17) |
| Chỉ dẫn dự án | **AGENTS.md** cộng một file mỏng riêng cho hãng (CLAUDE.md có thể trỏ tới nó) | Chuẩn đang hội tụ giữa các hãng (chương 17) |
| Số liệu quan sát | **OpenTelemetry** | Mọi bộ agent lớn đều xuất hoặc xuất được |
| Sự kiện và kiểm toán | Schema JSON của bạn, chỉ ghi thêm | Bạn sở hữu lịch sử |
| Đặc tả agent | JSON/YAML của bạn, dựng lại cho từng bộ chuyển đổi | Một danh mục, nhiều động cơ |
| Kết quả | Nhánh git, file, báo cáo thuần văn bản | Dùng được bất kể ai làm ra |
| Agent nói chuyện với agent giữa các tổ chức | Theo dõi **A2A** (chương 17) | Công cụ của Claude chưa hỗ trợ |

## Chọn khoang xưởng (runner)

| Runner | Ưu | Nhược | Dùng cho |
|---|---|---|---|
| **Claude Agent SDK** trong container của bạn | Toàn bộ harness Claude Code; mạng của bạn, dữ liệu của bạn; hook chạy trong tiến trình của bạn | Bạn phải host sandbox, co giãn, vá lỗi | Khoang mặc định cho việc code, file và shell |
| **Managed Agents** (beta) | Không phải chạy sandbox; agent được lưu có phiên bản; lịch chạy; nhiều agent | Beta; có trạng thái phía hãng (lưu giữ dữ liệu); ít nút chỉnh hơn | Nhóm không muốn host sandbox; job bất đồng bộ dài |
| Vòng lặp **Messages API** | Phụ thuộc ít nhất; thấy từng lượt | Bạn tự viết công cụ và quản lý ngữ cảnh | Trợ lý hẹp chỉ dùng công cụ của riêng bạn |
| **SDK của hãng khác** | Nguồn thứ hai; điểm mạnh riêng | Ngữ nghĩa khác về quyền, hook, chi phí | Độc lập, việc đặc thù (chương 17) |

Bộ điều phối chọn runner theo đặc tả agent (một trường `runner`) hoặc theo tenant (luật về nơi lưu dữ liệu).

### Khoang thứ hai: `ManagedAgentsRunner`

[`code/garage/managed_runner.py`](../code/garage/managed_runner.py) cài đặt cùng hợp đồng `Runner` trên Claude
Managed Agents (**beta**). Các lời gọi được chép từ
[quickstart chính thức](https://platform.claude.com/docs/en/managed-agents/quickstart):
`client.beta.agents.create` (một lần cho mỗi đặc tả), `client.beta.environments.create` (một lần),
`client.beta.sessions.create` (một lần cho mỗi job), rồi mở `client.beta.sessions.events.stream`, gửi
`user.message` và đọc sự kiện tới `session.status_idle`. Danh sách công cụ của đặc tả được dịch sang bộ công cụ của
Managed Agents theo [trang Tools](https://platform.claude.com/docs/en/managed-agents/tools): tắt tất cả
(`default_config: {enabled: false}`), rồi chỉ bật đúng các công cụ đặc tả cho phép (`Read` → `read`, `Bash` → `bash`…).
Công cụ không có tương đương thì báo lỗi ngay, thay vì âm thầm cấp nhiều quyền hơn.

Viết runner thứ hai làm lộ ra những chỗ hai khoang **không** giống nhau, và đó là bài học chính:

| Khía cạnh | `ClaudeSDKRunner` | `ManagedAgentsRunner` |
|---|---|---|
| Nơi agent chạy | Container của bạn, trong `workdir` | Sandbox trên cloud của Anthropic; file vào ra qua API |
| Hook chính sách `PreToolUse` | Chạy trong tiến trình của bạn | Không chạy; dùng giới hạn mạng của environment và permission policies |
| Chi phí mỗi job | `total_cost_usd` trong kết quả | Không có trong luồng sự kiện; lấy từ báo cáo usage |
| Trạng thái | Bản ghi trên đĩa (hoặc `SessionStore`) | Session lưu phía hãng cho tới khi xóa |

Runner được test với một client giả có đúng hình dạng các lời gọi trong quickstart
([`code/tests/test_managed_runner.py`](../code/tests/test_managed_runner.py)); nó chưa được chạy thật trong lần biên
soạn này vì không có API key.

### Phác thảo: runner cho hãng thứ hai

Một runner cho hãng khác (ví dụ OpenAI Agents SDK hay một harness mã nguồn mở, [chương 17](17-ecosystem-comparison.md))
cần trả lời đúng bốn câu hỏi mà bảng trên đã trả lời cho Managed Agents:

1. **Công cụ**: đặc tả nói `Read, Grep, Bash`; hãng đó gọi chúng là gì, và công cụ nào không có tương đương?
2. **Quyền và chính sách**: hook trước khi gọi công cụ có không? Nếu không, chặn ở đâu (sandbox, proxy mạng)?
3. **Giới hạn**: tương đương của `max_turns`, `max_budget_usd`, timeout là gì?
4. **Sự kiện và chi phí**: luồng sự kiện nào ánh xạ sang `tool.called`, `tool.blocked`, `job.finished`; chi phí lấy ở đâu?

Viết câu trả lời thành một bảng như trên **trước khi** viết code, và một test với client giả như `FakeClient`. Phần còn
lại của nền tảng không đổi.

## Các mẫu session (từ hướng dẫn hosting của SDK)

Agent SDK chạy một tiến trình con `claude` cho mỗi session, sở hữu một shell, một thư mục làm việc và các file bản ghi.
[Hướng dẫn hosting](https://code.claude.com/docs/en/agent-sdk/hosting) nêu bốn mẫu:

| Mẫu | Vòng đời container | Dùng cho | Trong chiếc xe |
|---|---|---|---|
| **Dùng một lần** (ephemeral) | Mỗi job một container, xong thì hủy | Việc đơn lẻ: sửa một lỗi, trích xuất dữ liệu | Xe thuê trả lại sau một chuyến |
| **Chạy lâu** (long-running) | Container thường trực chứa nhiều session | Chatbot, agent xử lý hộp thư, luồng việc lớn | Bến taxi có tài xế chờ sẵn |
| **Lai** (hybrid) | Container dùng một lần, tiếp tục từ `SessionStore` | Việc tạm dừng hàng giờ hay hàng ngày | Xe trả lại giữa các chuyến, sổ nhật ký giữ ở văn phòng |
| **Container nhiều agent** | Nhiều tiến trình SDK trong một container | Các agent cộng tác chặt chẽ | Một đoàn xe dùng chung một bãi |

Tài nguyên khởi điểm theo hướng dẫn: khoảng **1 GiB RAM, 5 GiB đĩa và 1 CPU cho mỗi agent**, sau đó đo bộ nhớ đỉnh
với độ dài session của bạn: `số agent mỗi máy = (RAM máy − phần dành cho hệ thống) / trần RAM mỗi session`. Với session
chạy lâu, ghim mỗi session vào một container bằng consistent hashing theo session ID.

## Đa tenant: khách riêng, chìa khóa riêng

Mỗi tenant phải được cô lập với mọi tenant khác ở từng lớp:

| Lớp | Cô lập |
|---|---|
| Danh tính | Tenant lấy từ người dùng đã xác thực, không bao giờ từ prompt hay output của model |
| File | Thư mục làm việc riêng cho mỗi job; container riêng cho mỗi job hoặc mỗi tenant |
| Cấu hình harness | `setting_sources=[]`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `CLAUDE_CONFIG_DIR` riêng cho mỗi tenant ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)) |
| Session | Tiền tố `SessionStore` riêng cho mỗi tenant |
| Mạng | Luật mạng ra riêng cho mỗi tenant ở proxy |
| Công cụ | MCP server kiểm tra tenant ở mọi lời gọi |
| Khóa bí mật | Thông tin xác thực riêng cho mỗi tenant do proxy gắn vào |
| Ngân sách và quota | Theo tenant trong sổ cái |
| Dữ liệu | Lưu giữ và vùng theo tenant; mỗi runner giữ gì ở đâu |

## Một job từ đầu đến cuối

Phần này mô tả hành vi theo thời gian; hai sơ đồ ở trên mô tả cấu trúc.

1. Người dùng gọi `POST /jobs {agent: "fixer", input: …}`; gateway xác thực và gắn tenant.
2. Bộ điều phối nạp đặc tả `fixer` (ghi lại phiên bản), kiểm tra tenant có được dùng không, kiểm tra quota và ngân sách
   (trường hợp xấu nhất = `max_budget_usd` của đặc tả), ghi `job.queued`.
3. Một worker nhận job khi có chỗ trống, chuẩn bị thư mục làm việc (bản checkout git repo của tenant, trên một nhánh
   mới), và gọi runner.
4. Runner khởi động harness trong sandbox với công cụ, giới hạn của đặc tả và hook chính sách. Mỗi tool call thành một
   sự kiện; lời gọi bị chặn thành `tool.blocked`.
5. Agent hoàn thành (hoặc chạm giới hạn). Runner trả về `RunResult`; bộ điều phối ghi chi phí và trạng thái, và lưu
   artifact (nhánh, báo cáo).
6. Gateway thông báo cho người dùng; mọi việc không đảo ngược được (merge) chờ người dùng duyệt (chương 14).

### Sơ đồ tuần tự

Đúng các bước trên, theo code của nền tảng mẫu (`garage`: gateway, dispatcher, workspace, runner, ledger):

```text
Người dùng   Identity proxy   Gateway        Dispatcher       Workspace(git)    Runner / harness     Ledger
    │ POST /jobs   │              │               │                 │                  │                │
    │─────────────▶│ ký JWT       │               │                 │                  │                │
    │              │─────────────▶│ kiểm JWT,     │                 │                  │                │
    │              │              │ tenant=claim  │                 │                  │                │
    │              │              │──submit──────▶│ ngân sách:      │                  │                │
    │              │              │               │ đã tiêu+giữ chỗ │                  │                │
    │              │              │               │────────────────────────────────────────────────────▶│ job.queued
    │◀────────202 {id}────────────│               │                 │                  │                │
    │              │              │               │──prepare───────▶│ clone, nhánh     │                │
    │              │              │               │                 │ garage/<job>     │                │
    │              │              │               │──run (wait_for timeout)───────────▶│ vòng lặp agent │
    │              │              │               │                 │                  │──tool.called──▶│
    │              │              │               │◀──────────RunResult (text, cost, turns)│            │
    │              │              │               │──finish────────▶│ commit, push     │                │
    │              │              │               │────────────────────────────────────────────────────▶│ approval.requested
    │ GET /jobs/{id} ─────────────▶ needs_approval│                 │                  │                │
    │ (người khác) POST /approve ─▶ vai trò approver, khác người gửi │                  │                │
    │              │              │──merge───────────────────────▶ │ merge vào main   │                │
    │              │              │────────────────────────────────────────────────────────────────────▶│ approval.granted, job.merged
```

Mỗi mũi tên vào cột **Ledger** là một dòng chỉ ghi thêm; đọc lại cột đó là đọc lại toàn bộ câu chuyện của job. Mỗi
bước có test trong [`code/tests/test_garage_exercises.py`](../code/tests/test_garage_exercises.py).

## Mua hay tự xây, theo từng thành phần

| Thành phần | Thường mua/dùng sẵn | Thường tự xây |
|---|---|---|
| Model | API của nhà cung cấp | — |
| Harness | Agent SDK / Managed Agents | Chỉ một bộ chuyển đổi mỏng |
| Sandbox | Container, nhà cung cấp sandbox | Cấu hình |
| Danh tính | Nhà cung cấp định danh / proxy sẵn có | Ánh xạ tenant |
| Bộ điều phối, sổ cái, danh mục, chính sách | — | **Có**: đây là sản phẩm của bạn |
| Hệ thống quan sát | Một bộ OpenTelemetry | Dashboard và cảnh báo của bạn |
| Cổng công cụ | SDK của MCP | Các MCP server cho hệ thống của bạn |

Những thứ bạn tự xây chính là những thứ làm bạn độc lập: hợp đồng, sổ sách, chính sách và quan hệ với khách hàng.

## Kế hoạch rút lui

Hãy viết nó khi mọi thứ còn đang tốt:

- Có những bộ chuyển đổi runner nào, và agent nào chạy trên cái nào?
- Mỗi đặc tả agent có dựng lại được cho một runner thứ hai không? Tính năng nào (hook, subagent) không có tương đương ở
  đó?
- Bản ghi và artifact có đọc được mà không cần hãng không?
- Một lần model ngừng hỗ trợ hay một lần đổi giá làm bạn tốn bao nhiêu, và chuyển đổi mất bao lâu (chạy lại evals,
  chương 12)?

## Lỗi thường gặp

- **Để lộ kiểu dữ liệu của hãng ra API của bạn**: khi đó mọi client đều phụ thuộc vào hãng.
- **Để model chọn tenant, repo hay tài khoản** từ văn bản. Hãy gắn chúng từ yêu cầu đã xác thực.
- **Một container dùng chung khổng lồ** với cấu hình và bộ nhớ dùng chung.
- **Tự xây harness** thay vì bộ điều phối: khi đó bạn phải bảo trì luôn cả việc của hãng sản xuất.
- **Không có sổ chi phí**: hóa đơn đầu tiên là lần đầu tiên có người thấy số tiền đã tiêu.
- **Giả làm hãng sản xuất**: luật về thương hiệu và đăng nhập vẫn áp dụng (chương 2).

## Cần viết
- Chạy thật `ManagedAgentsRunner` với API key, ghi lại sự kiện và chi phí.
- Một runner thật cho hãng thứ hai, theo phác thảo ở trên.
