# 19. Tự xây: nền tảng agent tối giản trên Claude Agent SDK

**Trạng thái:** Nháp · **Mục tiêu:** người đọc tự xây, test và mở rộng một nền tảng agent nhỏ nhưng đầy đủ, `garage`,
có phần lõi không phụ thuộc hãng nào, với Claude Agent SDK là khoang xưởng đầu tiên.

> **Trong chiếc xe.** Ta mở một đại lý nhỏ với một kệ trưng bày, một quầy đặt chỗ, một sổ nhật ký, một quyển quy chế
> và một xưởng mà, lúc này, chỉ nhận một thương hiệu khung gầm. Mọi thứ đều nhỏ, nhưng mọi phòng của chương 18 đều có,
> nên khi mở rộng kinh doanh chỉ cần nới rộng các phòng, không phải thêm phòng còn thiếu.

Toàn bộ code nằm ở [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage), dưới 500 dòng
Python, phần lõi chỉ dùng thư viện chuẩn, và được test trong [`code/tests/test_garage.py`](../code/tests/test_garage.py).
Tên biến và chú thích trong code giữ tiếng Anh để khớp với SDK.

```text
code/garage/
├── contracts.py    AgentSpec, Job, Event, RunResult, Runner      (kiểu dữ liệu riêng của nền tảng)
├── catalog.py      nạp + kiểm tra đặc tả agent từ agents/*.json  (phòng trưng bày)
├── policy.py       bash_block_reason + hook PreToolUse cho SDK   (quyển quy chế)
├── ledger.py       SQLite: job, sự kiện, chi tiêu                (sổ nhật ký và kế toán)
├── dispatcher.py   submit (kiểm tra ngân sách) + run (giới hạn chỗ) (quầy đặt chỗ)
├── runners.py      ClaudeSDKRunner, ScriptedRunner               (các khoang xưởng)
├── __main__.py     python -m garage agents | run                 (quầy giao tiếp)
└── agents/         reader.json, fixer.json                       (hai chiếc xe)
```

Sơ đồ [thiết kế chi tiết ở chương 18](18-agent-platform-architecture.md) ghi tên các module này bằng chữ vàng, để bạn
thấy mỗi file nằm ở vùng nào.

## Bước 0: chạy thử

```bash
cd code
python -m unittest discover -s tests            # offline, không cần key
python -m garage agents                         # liệt kê danh mục
python -m garage run --fake "hello"             # chạy thử với khoang giả lập theo kịch bản
```

Lần chạy thử in ra các sự kiện của một job:

```text
job.queued     {'agent': 'reader'}
job.started    {'workdir': 'garage-work/demo/60a714909b8e'}
tool.called    {'tool': 'Read'}
job.finished   {'ok': True, 'error': None, 'cost_usd': 0.01, 'turns': 2, 'session_id': None, 'text': 'done'}
status: succeeded  tenant spend: $0.0100
```

Khi đã cài SDK và đặt thông tin xác thực (`pip install claude-agent-sdk`, `ANTHROPIC_API_KEY`), bỏ `--fake` để chạy
một agent thật. Thư mục làm việc của job ban đầu trống; hãy đặt file vào trước, hoặc mở rộng `run_job` (bước 7).

## Bước 1: các hợp đồng (không phụ thuộc hãng)

[`contracts.py`](../code/garage/contracts.py) định nghĩa các kiểu dữ liệu từ chương 18. Phép thử tính độc lập rất đơn
giản: `grep -n claude_agent_sdk code/garage/*.py` chỉ tìm thấy nó **duy nhất** trong `runners.py`.

## Bước 2: phòng trưng bày (danh mục)

Một agent là một file JSON. Agent `reader`:

```json
{
  "name": "reader",
  "description": "Reads files in its working folder and answers questions about them. Never edits.",
  "prompt": "You answer questions about the files in your working folder. Read before you answer, quote file names, and say so when something is not there.",
  "tools": ["Read", "Glob", "Grep"],
  "max_turns": 15,
  "max_budget_usd": 0.5,
  "effort": "low"
}
```

[`catalog.py`](../code/garage/catalog.py) từ chối ngay lúc nạp mọi thứ nền tảng không quản lý được: tên sai, công cụ
lạ, mức effort không tồn tại, ngân sách hay giới hạn lượt ngoài khoảng cho phép, tên trùng. Kiểm tra ở phòng trưng bày
rẻ hơn một sự cố trong xưởng.

## Bước 3: quyển quy chế (chính sách)

[`policy.py`](../code/garage/policy.py) giữ luật dưới dạng một hàm thuần, `bash_block_reason(command)`, test được mà
không cần SDK, rồi bọc nó vào hình dạng hook PreToolUse của SDK:

```python
def make_pre_tool_use_hook(emit):
    async def pre_tool_use(input_data, tool_use_id, context):
        tool = input_data.get("tool_name", "")
        command = input_data.get("tool_input", {}).get("command", "")
        reason = bash_block_reason(command) if tool == "Bash" else None
        if reason:
            emit("tool.blocked", {"tool": tool, "reason": reason})
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                           "permissionDecision": "deny",
                                           "permissionDecisionReason": f"Blocked by platform policy: {reason}"}}
        emit("tool.called", {"tool": tool})
        return {}
    return pre_tool_use
```

Hook làm hai việc: phanh và hộp đen ghi hành trình. Mỗi tool call trở thành một sự kiện trong sổ cái.

## Bước 4: sổ nhật ký (sổ cái)

[`ledger.py`](../code/garage/ledger.py) gồm ba bảng SQLite: `jobs`, `events` (chỉ ghi thêm), `spend`. Nó trả lời các
câu hỏi của chương 9, 10 và 14: chuyện gì đã xảy ra trong job X, theo thứ tự nào; tenant Y đã tiêu bao nhiêu.

Khi lên production, giữ nguyên giao diện và chuyển sang PostgreSQL, hoặc sang một luồng sự kiện cộng cơ sở dữ liệu.

## Bước 5: quầy đặt chỗ (bộ điều phối)

[`dispatcher.py`](../code/garage/dispatcher.py) có hai việc:

```python
def submit(self, tenant, agent, prompt):
    spec = self.catalog.get(agent)
    if self.ledger.spent(tenant) + spec.max_budget_usd > self.tenant_budget_usd:
        raise BudgetExceeded(...)           # từ chối chuyến đi trước khi nó bắt đầu
    job = self.ledger.create_job(tenant, agent, prompt)
    self.ledger.add_event(job.id, "job.queued", {"agent": agent})
    return job

async def run_job(self, job):
    workdir = self.workroot / job.tenant / job.id      # mỗi job một thư mục
    async with self.slots:                              # giới hạn số chạy đồng thời
        ...
        result = await self.runner.run(spec, job.prompt, str(workdir), emit)
        # ghi chi phí + trạng thái; runner sập thì job bị đánh dấu failed, quầy vẫn làm việc tiếp
```

Việc kiểm tra ngân sách dùng **trường hợp xấu nhất** (`max_budget_usd` của đặc tả), nên một tenant không thể khởi động
nhiều chuyến hơn số tiền nó trả nổi.

## Bước 6: khoang xưởng đầu tiên (Claude Agent SDK)

[`runners.py`](../code/garage/runners.py) chuyển một `AgentSpec` thành tùy chọn SDK, áp dụng mặc định an toàn của
chương 7 và các công tắc đa tenant từ hướng dẫn hosting:

```python
ClaudeAgentOptions(
    system_prompt=spec.prompt,
    model=spec.model,
    tools=list(spec.tools),              # công cụ dựng sẵn duy nhất agent này thấy
    allowed_tools=list(spec.tools),      # và chúng chạy không cần hỏi
    permission_mode="dontAsk",           # không ai ở đó để duyệt: từ chối phần còn lại
    cwd=workdir,                         # mỗi job một thư mục
    setting_sources=[],                  # không nạp CLAUDE.md hay cấu hình từ máy chủ
    env={"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
    max_turns=spec.max_turns,
    max_budget_usd=spec.max_budget_usd,
    effort=spec.effort,
    hooks={"PreToolUse": [HookMatcher(hooks=[make_pre_tool_use_hook(emit)])]},
)
```

Sau đó nó lặp qua `query(...)`, giữ `ResultMessage`, và chuyển thành `RunResult`. Vì `query()` đơn lẻ ném ngoại lệ sau
một kết quả lỗi, runner giữ lại kết quả đã nhận và chỉ báo lỗi tiến trình khi không có kết quả nào tới.

`ScriptedRunner` cài đặt cùng hợp đồng mà không cần model. Đó là cách test bộ điều phối, chính sách và sổ cái, và cách
demo nền tảng mà không tốn tiền.

## Bước 7: bài tập để mở rộng

Mỗi bài tập thêm một phòng của chương 18. Hãy viết test trước.

| # | Bài tập | Chương |
|---|---|---|
| 1 | **Chuẩn bị thư mục làm việc**: clone repo của tenant sang một nhánh mới trước khi chạy; push nhánh sau khi chạy | 11, 13 |
| 2 | **Timeout theo đồng hồ**: bọc `runner.run` trong `asyncio.wait_for`; ghi `job.timeout` | 11 |
| 3 | **HTTP gateway**: `POST /jobs`, `GET /jobs/{id}`, `GET /jobs/{id}/events` (`http.server` của thư viện chuẩn hoặc một framework); tenant lấy từ header xác thực do identity proxy đặt | 18 |
| 4 | **Container mỗi job**: chạy SDK trong container có proxy mạng ra; truyền khóa bí mật qua proxy, không qua `env` | 7 |
| 5 | **Kho session**: thêm một `SessionStore` để job tiếp tục được trên worker khác | 11 |
| 6 | **Duyệt**: kết quả của `fixer` thành bản nháp; `POST /jobs/{id}/approve` thực hiện merge | 14 |
| 7 | **Cây trực tiếp**: phát sự kiện `SubagentStart`/`SubagentStop` và vẽ cây agent | 9, 16 |
| 8 | **Làn eval**: chạy `mini_eval` cho từng agent trong danh mục trên CI | 12 |
| 9 | **Khoang thứ hai**: một `ManagedAgentsRunner` hoặc runner của hãng khác; chọn theo đặc tả bằng trường `runner` | 2, 17, 18 |
| 10 | **Chính sách theo tenant**: nạp luật theo tenant (ví dụ "không có Bash") | 7, 14 |

### Lời giải bài tập 1, 2, 3, 5, 6, 7, 8, 9 và 10

Chín bài tập đã có lời giải trong code, kèm test
([`code/tests/test_garage_exercises.py`](../code/tests/test_garage_exercises.py),
[`code/tests/test_garage_more.py`](../code/tests/test_garage_more.py)):

| # | Lời giải | Điểm đáng học |
|---|---|---|
| 1 | [`garage/workspace.py`](../code/garage/workspace.py): clone repo của tenant, tạo nhánh `garage/<job>`; sau khi chạy, commit và push nhánh nếu có thay đổi | Kết quả rời khỏi worker ngay khi job xong ([chương 15](15-case-study-admin-console.md)); không gì chạm vào `main` |
| 2 | `Dispatcher(job_timeout_s=...)` bọc `runner.run` trong `asyncio.wait_for`; trạng thái `timed_out`, sự kiện `job.timeout` | Đồng hồ treo tường không phụ thuộc model ([chương 11](11-reliability.md)) |
| 3 | [`garage/gateway.py`](../code/garage/gateway.py): `POST /jobs`, `GET /jobs/{id}`, `GET /jobs/{id}/events`; tenant lấy từ JWT do identity proxy ký, gateway tự kiểm tra | Job của tenant khác trả 404, không phải 403, để không dò được id |
| 5 | [`garage/session_store.py`](../code/garage/session_store.py): `SessionStore` trên SQLite | Qua bộ test tương thích của chính Agent SDK ([chương 11](11-reliability.md)) |
| 6 | `POST /jobs/{id}/approve`: cần vai trò `approver` và **không phải người đã gửi job**; merge nhánh vào `main` | Nguyên tắc bốn mắt ([chương 14](14-human-in-the-loop-and-governance.md)) |
| 7 | [`garage/policy.py`](../code/garage/policy.py) `make_subagent_hooks`: hook `SubagentStart`/`SubagentStop` của SDK ghi `subagent.started`/`subagent.stopped` vào sổ; `agent_tree` dựng lại cây | Chỉ ghi id và loại agent, **không** ghi tin nhắn cuối của subagent (có thể chứa dữ liệu khách); subagent có "started" mà không có "stopped" là thứ đáng cảnh báo |
| 8 | [`garage/eval_lane.py`](../code/garage/eval_lane.py) và `python -m garage eval --threshold 0.8`: mỗi agent có `evals/<agent>.jsonl` được chạy trên bản sao mới của thư mục mẫu `evals/<agent>/`, chấm bằng `mini_eval` (chương 12); mã thoát 1 nếu dưới ngưỡng | Chạy qua **đúng runner của production**, nên lỗi ở cấu hình runner (công cụ, quyền) cũng bị bắt, không chỉ lỗi prompt |
| 9 | [`garage/managed_runner.py`](../code/garage/managed_runner.py): `ManagedAgentsRunner` (beta), chép từ quickstart | Hai khoang khác nhau ở đâu ([chương 18](18-agent-platform-architecture.md)) |
| 10 | `TenantPolicy` trong [`garage/contracts.py`](../code/garage/contracts.py) và `Dispatcher.effective_spec`: bỏ công cụ bị cấm, giới hạn agent được dùng, hạ trần chi phí mỗi job; gateway trả 403 khi agent không có trong hợp đồng | Chính sách **chỉ thu hẹp, không bao giờ nới**; trần thấp hơn cũng được dùng khi giữ chỗ ngân sách; sổ ghi `policy.applied` để kiểm toán biết vì sao agent thiếu công cụ |

Bài 7 và bài 8 đã chạy thật qua Agent SDK (2026-12-13):

```console
$ python -m garage eval            # agent reader, 3 case, model và công cụ đúng như trong danh mục
reader     pass 100%  $0.0158/case  median 2.679s
```

Với bài 7, một agent thử có công cụ `Read` và `Agent` được yêu cầu giao việc đọc `README.md` cho một subagent. Sổ ghi
đúng hai sự kiện, và `agent_tree` trả về `[("Explore", True)]`: harness đã chọn subagent dựng sẵn `Explore`, và nó đã
kết thúc. Hook không cho biết agent cha của một subagent, nên với cây nhiều tầng, hãy dùng cây từ OpenTelemetry
(`parent_agent_id`, chương 16).

Khi làm bài 3, một lỗi thiết kế lộ ra: kiểm tra ngân sách chỉ cộng **tiền đã tiêu**. Mười job gửi cùng lúc đều thấy
"đã tiêu 0 đồng" và đều qua. Bản sửa **giữ chỗ** ngân sách: cộng thêm hạn mức của mọi job còn `queued` hoặc `running`
của tenant đó (`test_budget_reserves_jobs_in_flight`).

### Chạy thật: agent `fixer` sửa một lỗi qua nền tảng

Một repo thử có `calc.py` (hàm `add` trả `a - b`) và một test hỏng. Lệnh:

```bash
cd code
python -m garage run --agent fixer --repo /path/to/tenant.git --timeout 500 \
  "The test in test_calc.py fails. Fix the code. The test command is: python3 -m unittest -q test_calc"
```

Kết quả thật khi viết sách (Claude Agent SDK, model mặc định của đặc tả `fixer`):

```text
job.queued     {'agent': 'fixer'}
job.started    {'workdir': '.../work/demo/5ba0f591cda7'}
workspace.prepared {'branch': 'garage/5ba0f591cda7', 'base': 'c91552d'}
tool.called    {'tool': 'Bash'}
tool.called    {'tool': 'Edit'}
tool.called    {'tool': 'Bash'}
workspace.saved {'pushed': True, 'branch': 'garage/5ba0f591cda7', 'commit': 'c13fa74'}
approval.requested {'branch': 'garage/5ba0f591cda7'}
job.finished   {'ok': True, 'cost_usd': 0.0732401, 'turns': 4, ...}
status: needs_approval  tenant spend: $0.0732
```

Agent chạy test, sửa đúng một dòng (`a - b` thành `a + b`), chạy lại test, trong 4 lượt và **$0,073**. Nhánh đã được
push; job dừng ở `needs_approval` chờ người duyệt.

**Bài học từ lần chạy thật.** Nhánh đầu tiên mang theo cả `__pycache__/*.pyc`: agent chạy test, Python sinh file
biên dịch, và `git add --all` gom hết. Repo thử không có `.gitignore`, và repo của khách hàng cũng có thể không có.
Bản sửa: `prepare()` ghi một danh sách loại trừ cố định vào `.git/info/exclude` của job (file biên dịch,
`node_modules/`, `.env`, `*.pem`, `*.key`…), có test kiểm tra nhánh chỉ chứa file thật sự được sửa. Đây là loại lỗi chỉ
thấy được khi chạy thật, và là lý do mỗi bài học của sách kết thúc bằng một lần chạy thật.

### Đo tải: một máy chạy được bao nhiêu session SDK cùng lúc

Mỗi session của Agent SDK là **một tiến trình Claude Code riêng**. Ví von: mỗi chuyến xe cần một khoang xưởng có người
trực; khoang thì tốn chỗ (RAM), người trực thì tốn sức (CPU), còn xăng (token) do hãng tính riêng.
[`code/examples/load_test.py`](../code/examples/load_test.py) khởi động N session cùng lúc, mỗi session đọc một file nhỏ
và trả lời một con số, rồi đo thời gian, số session đúng, chi phí và bộ nhớ đỉnh của các tiến trình Claude Code (trừ
những tiến trình đã chạy sẵn trên máy).

Máy đo: container 4 CPU, 16 GB RAM; model `haiku`; ngày 2026-12-13:

| N đồng thời | Đúng | Thời gian (cả đợt) | Chi phí | RAM đỉnh | RAM mỗi session |
|---|---|---|---|---|---|
| 1 | 1/1 | 2,5 s | $0,0006 | 148 MB | 148 MB |
| 4 | 4/4 | 2,3 s | $0,0014 | 595 MB | 149 MB |
| 8 | 8/8 | 2,5 s | $0,0028 | 1.193 MB | 149 MB |
| 16 | 16/16 | 3,0 s | $0,0056 | 2.323 MB | 145 MB |
| 32 | 32/32 | 4,2 s | $0,0112 | 4.619 MB | 144 MB |
| 48 | 48/48 | 7,3 s | $0,0159 | 6.774 MB | 141 MB |

Đọc bảng:

- **RAM là giới hạn dễ thấy nhất**: khoảng **145 MB mỗi session**, gần như không đổi. Máy 16 GB, chừa chỗ cho hệ điều
  hành và nền tảng, chứa được vào khoảng 80-90 session nhẹ; đặt `max_concurrency` thấp hơn thế nhiều.
- **CPU lộ ra sau**: tới 32 session, thời gian gần như không tăng (việc chủ yếu là chờ API). Ở 48, thời gian gấp ba lần
  một session: khởi động 48 tiến trình trên 4 CPU là việc nặng.
- Việc ở đây cực nhẹ (một lần đọc file, hai lượt). Session thật chạy lâu hơn, đọc nhiều hơn, chạy lệnh và có thể sinh
  subagent (mỗi subagent cũng tốn ngữ cảnh, nhưng chạy trong cùng tiến trình). Hãy đo lại với việc thật của bạn.
- Thứ chưa đo ở đây và thường chạm trước RAM ở quy mô lớn: **rate limit của API** (token mỗi phút của tổ chức). Bộ điều
  phối nên giới hạn cả số session lẫn tốc độ.

Từ bảng này ra một quy tắc định cỡ đơn giản: `max_concurrency ≈ (RAM dành cho worker) / (RAM đỉnh mỗi session × 2)`, hệ
số 2 cho session nặng hơn bài đo. Với 8 GB dành cho worker: khoảng 28 session mỗi máy, rồi thêm máy khi hàng đợi dài ra
(chương 18).

## Bước 8: từ garage lên production

```text
[ ] Gateway đặt sau nhà cung cấp định danh; tenant gắn từ token
[ ] Danh mục trong git, có review; job ghi phiên bản đặc tả
[ ] Runner trong container: giới hạn CPU/RAM, đĩa tạm, allowlist mạng ra, không có khóa bí mật bên trong
[ ] Hook chính sách + công cụ tối thiểu + dontAsk; duyệt cho hành động không đảo ngược được
[ ] Sổ cái trong cơ sở dữ liệu được quản lý; sự kiện chỉ ghi thêm; đặt thời hạn lưu giữ
[ ] Bản ghi trong SessionStore; artifact trong git hoặc object storage
[ ] OpenTelemetry gửi tới collector; cảnh báo theo chương 9
[ ] Ngân sách mỗi job, mỗi tenant, toàn cục; giới hạn chạy đồng thời; lùi lại khi chạm rate limit
[ ] Eval guardrail và eval agent trên CI; ghim phiên bản SDK và model
[ ] Nút dừng khẩn: dừng bộ điều phối và mọi session đang chạy
[ ] Đã review điều khoản, thương hiệu và xử lý dữ liệu (chương 2, 14)
```

## Bạn đã học được gì khi tự xây

- Một nền tảng agent phần lớn là **phần mềm bình thường**: hàng đợi, cơ sở dữ liệu, xác thực, container, test. Model và
  harness là linh kiện mua về.
- Những phần làm nó **thuộc về bạn** (hợp đồng, danh mục, chính sách, sổ cái) đều nhỏ và test được mà không cần model.
- **Claude Agent SDK** cho bạn cả một harness trong một lớp; mọi thứ riêng của Claude nằm gọn trong một bộ chuyển đổi.
- **Tính độc lập** là một thuộc tính bạn kiểm thử được: grep tìm import của hãng, chạy bộ test với runner giả, và giữ
  một kế hoạch rút lui.

## Cần viết
- Lời giải bài tập 4 (container mỗi job, proxy mạng ra giữ khóa bí mật), có test.
- Bài test tải với việc thật (nhiều lượt, có `Bash`) và đo rate limit của API ở quy mô lớn.
