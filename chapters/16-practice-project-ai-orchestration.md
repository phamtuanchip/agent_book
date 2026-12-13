# 16. Dự án thực hành: ai-orchestration, dashboard agent tự làm

**Trạng thái:** Nháp (Lab 1-5 và 8 có code và test; các lab còn lại là đề bài) · **Mục tiêu:** hiểu agent Claude thật sự hoạt
động thế nào bằng cách tự xây táp-lô theo dõi chúng.

> **Trong chiếc xe.** Cách nhanh nhất để hiểu một chiếc xe là tự làm bảng đồng hồ cho nó: bạn phải học mỗi cảm biến
> báo gì, khi nào máy chạy không tải, xăng đi đâu. Ở đây bạn làm táp-lô (và sau đó một bàn điều phối nhỏ) cho chính
> các agent Claude của bạn. Lab 1 lắp **cảm biến** ([`code/hooks/observe.py`](../code/hooks/observe.py)). Lab 2 đọc
> **đồng hồ xăng** từ sổ hành trình. Lab 3 dựng **táp-lô** (Live Map). Lab 4 thêm **hộp đen** lưu lịch sử. Lab 11 biến
> táp-lô thành **bàn điều phối** bằng nền tảng ở [chương 19](19-build-a-minimal-platform.md).

## Vì sao làm dự án này

Đọc tài liệu giúp hiểu agent; tự xây màn hình theo dõi giúp thấy chúng hành xử ra sao: khi nào một session chờ bạn,
subagent bắt đầu và kết thúc thế nào, token đi đâu, hook và bản ghi chứa gì, và việc giao đi mong manh đến mức nào.

**ai-orchestration** là tên dự án; code nằm trong package [`code/watchtower`](../code/watchtower) ("tháp canh"). Nó
chỉ dùng thư viện chuẩn Python, không cần API key, không gọi model, và **chỉ đọc**: nó không bao giờ điều khiển agent.
Mỗi bài lab ứng với một chương của sách.

| Lab | Xây | Bạn học được (chương) | Code |
|---|---|---|---|
| 1 | Hook quan sát ghi `session id + agent id + sự kiện + thời gian` vào log cục bộ | Hook, vòng đời, quan sát không tốn token (8) | `hooks/observe.py` |
| 2 | Đọc bản ghi session → token theo session và theo subagent | Vòng lặp agent và chi phí (1, 10) | `watchtower/transcripts.py` |
| 3 | Bộ chiếu → **Live Map**: trạng thái từng session và subagent, trên terminal và trang web | Loại agent, vòng đời subagent (3, 4) | `watchtower/projector.py`, `server.py` |
| 4 | Lịch sử trong SQLite, nạp tăng dần, có test | Lưu bền, độ tin cậy (11, 12) | `watchtower/store.py` |
| 5 | Cảnh báo: session kẹt, chờ quá lâu, tốn quá ngân sách | Cái gì đáng cảnh báo (9, 10) | `watchtower/alerts.py` |
| 6 | Đưa lên mạng sau một identity proxy, dưới dạng PWA cho điện thoại | Guardrail ở lớp môi trường (7) | Đề bài |
| 7 | So sánh với màn hình chính thức: Agent view, `/usage`, Remote Control, OpenTelemetry | Hãng đã cho sẵn gì (9, 13) | Đề bài |
| 8 | Cây agent lồng nhau cha → con → cháu từ OpenTelemetry | Cây nhiều agent (4, 9) | `watchtower/tree.py`, `code/otel/` |
| 9 | Tab Admin: hành động có quyền, có kiểm toán | Thiết kế bảo mật cho công cụ quyền lực (7, 15) | Đề bài |
| 10 | Plugin giao diện: thêm/bớt tab trong iframe sandbox | Mở rộng và cô lập (6, 7) | Đề bài |
| 11 | Bộ chạy agent: khởi động, đặt ngân sách, dừng agent từ dashboard | Harness và bộ điều phối (2, 4, 10, 19) | Dùng `code/garage` |

Chuẩn bị (một lần):

```bash
git clone https://github.com/phamtuanchip/agent_book && cd agent_book/code
python3 -m unittest discover -s tests     # offline, không cần key
```

## Lab 1. Lắp cảm biến: hook quan sát

**Ý tưởng.** Claude Code gọi một lệnh của bạn ở mỗi sự kiện vòng đời và đưa sự kiện vào stdin dưới dạng JSON [1].
Lệnh đó chạy **bên ngoài** model, nên không tốn một token nào. `observe.py` ghi một dòng JSON cho mỗi sự kiện vào
`~/.agent-events.jsonl` (hoặc file trong biến `AGENT_EVENTS_LOG`), rồi thoát với mã 0 dù có chuyện gì: cảm biến hỏng
không được làm chết máy.

**Đăng ký hook.** Chép phần `hooks` của [`code/hooks/settings.example.json`](../code/hooks/settings.example.json) vào
`.claude/settings.json` của dự án bạn. File mẫu đăng ký `observe.py` cho chín sự kiện:

| Sự kiện | Khi nào | Live Map dùng để |
|---|---|---|
| `SessionStart` | Mở hoặc tiếp tục session | Ghi thư mục làm việc (`cwd`) |
| `UserPromptSubmit` | Bạn gửi một yêu cầu | Chuyển sang **đang chạy** |
| `PreToolUse`, `PostToolUse` | Trước và sau mỗi lần gọi tool | Đếm tool, nhớ tool gần nhất |
| `Notification` | Claude Code cần bạn (`permission_prompt`…) hoặc đang rảnh (`idle_prompt`) | **Chờ bạn** / **rảnh** |
| `SubagentStart`, `SubagentStop` | Một subagent bắt đầu, kết thúc | Vẽ subagent dưới session |
| `Stop` | Lượt trả lời kết thúc | **Rảnh** |
| `SessionEnd` | Session đóng | **Đã kết thúc** |

**Thử không cần Claude Code.** Hook chỉ là một chương trình đọc stdin, nên bạn tự đưa sự kiện vào được:

```bash
export AGENT_EVENTS_LOG=/tmp/events.jsonl
echo '{"session_id":"7f3a9c21-demo","hook_event_name":"UserPromptSubmit","prompt":"Tìm và sửa lỗi test"}' \
  | python3 hooks/observe.py
echo '{"session_id":"7f3a9c21-demo","hook_event_name":"PreToolUse","tool_name":"Read","tool_input":{"file_path":"a.py"}}' \
  | python3 hooks/observe.py
cat /tmp/events.jsonl
```

```text
{"ts": 1797125273.782, "session_id": "7f3a9c21-demo", "hook_event_name": "UserPromptSubmit"}
{"ts": 1797125274.031, "session_id": "7f3a9c21-demo", "hook_event_name": "PreToolUse", "tool_name": "Read"}
```

Để ý những gì **không** có trong log: câu prompt, đường dẫn file, nội dung lệnh. `observe.py` chỉ giữ danh sách
trường trong `KEEP` (id, tên sự kiện, tên tool, loại thông báo, `cwd`). Đó là một quyết định thiết kế: log quan sát
thường sống lâu hơn và được nhiều người đọc hơn dữ liệu gốc, nên nó không được chứa bí mật ([chương 7](07-guardrails-and-security.md)).

**Bạn học được gì.** Hook là "cảm biến gắn ngoài": rẻ, tin được, nhưng chỉ thấy những gì sự kiện mang theo. Ví dụ, sự
kiện hook không cho biết subagent nào sinh ra subagent nào; muốn có cây đầy đủ phải dùng OpenTelemetry (Lab 8).

**Bài tập.**
1. Thêm `permission_mode` vào `KEEP` và hiện nó trên Live Map. Kiểm tra trong tài liệu hook [1] rằng trường đó có thật.
2. Chạy hook trên một máy chậm: đo thời gian mỗi lần gọi (`time`). Vì sao hook quan sát phải nhanh và không được chặn?

## Lab 2. Đồng hồ xăng: token theo session và subagent

**Ý tưởng.** Claude Code lưu mỗi session thành một file JSONL trong `~/.claude/projects/<dự án>/<session_id>.jsonl`;
bản ghi của mỗi subagent nằm trong thư mục con `<session_id>/subagents/agent-<agent_id>.jsonl` (sự kiện
`SubagentStop` cho đường dẫn này qua trường `agent_transcript_path` [1]). Mỗi câu trả lời của model có một khối `usage`
giống hệt Messages API: `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens` [2].

```bash
python3 -m watchtower usage
```

```text
-home-user-agent-book
  0478ff88  msgs  165  read 42,791,680  (cache hit  97%)  wrote  275,365  subagents 0
```

Dòng trên là số đo thật của chính phiên viết chương này: 165 câu trả lời của model, model đã "đọc" tổng cộng gần 43
triệu token, nhưng 97% số đó là đọc từ cache, rẻ hơn nhiều so với input mới ([chương 10](10-cost-control.md)). Đó là
lý do một phiên agent dài vẫn có chi phí chấp nhận được: vòng lặp gửi lại toàn bộ hội thoại mỗi lượt, và prompt
caching biến phần lặp lại thành "xăng giá rẻ".

**Cái bẫy đã gặp khi viết lab này.** Một câu trả lời có nhiều khối nội dung (chữ, gọi tool) được ghi thành **nhiều
dòng** trong bản ghi, và mỗi dòng lặp lại cùng `message.id` và cùng `usage`. Cộng thẳng tất cả các dòng sẽ đếm gấp đôi
hoặc gấp ba. `transcripts.py` chỉ đếm mỗi `message.id` một lần; trên bản ghi của phiên này có 317 dòng assistant
nhưng chỉ 159 message khác nhau.

**Đọc một định dạng không được công bố.** Bản ghi là định dạng file nội bộ của Claude Code, không phải API có cam kết.
Vì vậy code đọc nó phòng thủ: bỏ qua dòng hỏng, chỉ dựa vào vài trường cần thiết, và có test với dữ liệu tổng hợp. Khi
cần số liệu chính thức cho cả tổ chức, dùng OpenTelemetry hoặc `/usage` [3][4].

**Bài tập.**
1. Nhân số token với bảng giá của model bạn dùng ([chương 20](20-claude-ecosystem-map.md), [M2] trong đó) để ra tiền
   theo session. Nhớ tách giá đọc cache và giá ghi cache.
2. Tìm session có tỉ lệ cache hit thấp nhất của bạn. Điều gì trong cách làm việc đã phá cache (đổi system prompt, đổi
   model giữa chừng, bật tắt tool)?

## Lab 3. Táp-lô: Live Map

**Ý tưởng.** Log sự kiện là một dòng chảy; người xem cần một **trạng thái**. Bộ chiếu (*projector*)
[`watchtower/projector.py`](../code/watchtower/projector.py) đọc các sự kiện theo thứ tự thời gian và "gập" chúng lại
thành một bức ảnh hiện tại: mỗi session đang ở trạng thái nào, có subagent nào. Đây là mẫu *event sourcing* thu nhỏ:
lưu sự kiện, tính trạng thái khi cần.

Máy trạng thái của một session:

| Sự kiện | Trạng thái mới |
|---|---|
| `UserPromptSubmit`, `PreToolUse`, `PostToolUse`, `SubagentStart` | `running` (đang chạy) |
| `Notification` với `permission_prompt`, `elicitation_dialog`, `elicitation_url_dialog`, `agent_needs_input` | `waiting` (chờ bạn) |
| `Notification` với `idle_prompt`, hoặc `Stop` | `idle` (rảnh) |
| `SessionEnd` | `ended`; mọi subagent thành `done` |
| `SessionStart` sau `ended` | `idle` (được tiếp tục) |

Thêm một cờ: session ở `running` mà quá 10 phút không có sự kiện mới bị đánh dấu **STUCK?** (có thể kẹt,
[chương 11](11-reliability.md)). Dấu hỏi là cố ý: một lệnh build dài cũng im lặng như một agent bị treo.

Với log mẫu gồm hai session (một session gọi subagent `Explore` rồi dừng ở hộp thoại xin quyền, một session đã xong):

```bash
python3 -m watchtower map
```

```text
idle     c09e11b4  last 01:27:56  tools 1  /work/book
waiting  7f3a9c21  last 01:27:55  tools 2  /work/my-dashboard
    └ done    Explore  a41be2d0  tools 2
```

Tool do subagent gọi được đếm cho subagent, không cho session: session `7f3a9c21` gọi `Read` và `Bash` (2 tool),
subagent gọi `Grep` và `Glob`. Nhờ vậy bạn thấy việc nào đã được giao đi.

**Trang web.** `python3 -m watchtower serve` mở http://127.0.0.1:8765, tự làm mới mỗi 3 giây:

![Live Map của watchtower với dữ liệu mẫu: một session rảnh, một session chờ quyền và subagent Explore đã xong](../assets/watchtower-live-map.png)

Máy chủ ([`server.py`](../code/watchtower/server.py)) chỉ có ba đường dẫn `GET`: `/` (trang), `/api/sessions` (Live
Map dạng JSON) và `/api/usage` (Lab 2). Mọi `POST` bị trả `405 read-only`, và máy chủ chỉ nghe ở `127.0.0.1`. Táp-lô
không có nút nào nối vào động cơ; muốn có nút, xem Lab 9 và Lab 11.

**Bài tập.**
1. Thêm trạng thái `compacting` khi gặp sự kiện `PreCompact` [1]. Viết test trước.
2. Hiện thời gian chờ: session ở `waiting` bao lâu rồi? Đây là chỉ số "agent đang tốn thời gian của người".

## Lab 4. Hộp đen: lịch sử trong SQLite

**Ý tưởng.** Log JSONL là nguồn sự thật: chỉ ghi thêm, rẻ, khó hỏng. Nhưng hỏi "tuần này tôi chạy bao nhiêu session,
session nào xin quyền nhiều nhất" trên một file lớn thì chậm. [`watchtower/store.py`](../code/watchtower/store.py) chép
log sang SQLite **tăng dần**:

- Nó nhớ đã đọc tới byte nào của log (bảng `cursor`), nên chạy lại chỉ đọc dòng mới và không bao giờ lưu trùng.
- Dòng cuối chưa có ký tự xuống dòng (hook đang ghi dở) được để lại cho lần sau.
- Nếu log ngắn hơn vị trí đã lưu (bị cắt hoặc xoay vòng), nó đọc lại từ đầu file mới.

```bash
python3 -m watchtower history
```

```text
13 new events from /tmp/events.jsonl -> ~/.agent-events.db
  c09e11b4  2026-12-13 01:27     0.0 min  prompts   1  tools    1  subagents  0  permission prompts 0
  7f3a9c21  2026-12-13 01:27     0.0 min  prompts   1  tools    2  subagents  1  permission prompts 1
```

Chạy lại lần nữa: `0 new events`. Và vì bảng `events` giữ đúng định dạng của log, `store.events(db)` đưa thẳng vào
`projector.project()` để dựng lại Live Map tại bất kỳ thời điểm nào: đó là hộp đen.

**Các test của Lab 1-4** nằm trong [`code/tests/test_watchtower.py`](../code/tests/test_watchtower.py): đếm token không
trùng, đọc thư mục subagent, máy trạng thái, cờ kẹt, dòng hỏng, nạp tăng dần qua cả dòng ghi dở và log bị xoay vòng,
máy chủ từ chối `POST`. Tất cả chạy offline với dữ liệu tổng hợp.

**Bài tập.**
1. Thêm lệnh `python3 -m watchtower tools` liệt kê tool được gọi nhiều nhất theo tuần.
2. Giới hạn kích thước: xóa sự kiện cũ hơn 90 ngày. Viết test chứng minh Live Map hiện tại không đổi sau khi xóa.

## Lab 5. Đèn cảnh báo

**Ý tưởng.** Táp-lô có hàng chục kim; đèn đỏ chỉ có vài cái. [`watchtower/alerts.py`](../code/watchtower/alerts.py)
có ba luật, mỗi luật dẫn tới một hành động rõ ràng ([chương 9](09-observability.md)):

| Luật | Khi nào | Bạn làm gì |
|---|---|---|
| `stuck` | Session `running` mà quá 10 phút không có sự kiện | Mở xem, có thể dừng |
| `waiting_long` | Session chờ bạn quá 15 phút | Trả lời nó, hoặc đổi quyền để nó khỏi phải hỏi |
| `over_budget` | Token đọc vào của một session vượt ngưỡng (mặc định 20 triệu) | Xem nó đang làm gì; có thể đang lặp |

Mỗi cảnh báo có **id cố định** (`stuck-<session>`), nên bộ gửi (`Notifier`) chỉ gửi **một lần** và im lặng cho tới khi
cảnh báo hết; hết rồi tái phát thì gửi lại. Id này cũng là thứ duy nhất một link tới trang admin được mang
([chương 15](15-case-study-admin-console.md)). Chạy một lần mỗi phút bằng timer hoặc cron:

```bash
python3 -m watchtower alerts                          # in ra terminal
python3 -m watchtower alerts --webhook https://...    # hoặc POST JSON tới một webhook
```

```text
ALERT waiting_long: 7f3a9c21 waiting for you for 543 min
1 active, 1 new
```

**Bài tập.** Thêm luật "subagent chạy quá lâu" và một kênh thông báo trên máy tính. Viết test trước.

## Lab 8. Cây agent từ OpenTelemetry

**Ý tưởng.** Hook không cho biết subagent nào sinh ra subagent nào. Sự kiện OpenTelemetry của Claude Code thì có: sự
kiện của một subagent mang `agent_id`, và `parent_agent_id` là agent đã sinh ra nó (vắng mặt khi cha là session chính;
cần Claude Code v2.1.310 trở lên); `session.id` nhóm chúng theo session [3].

**Dựng bộ thu (*collector*) cục bộ.** Thư mục [`code/otel`](../code/otel) có `docker-compose.yml` và `collector.yaml`:
OpenTelemetry Collector (bản contrib) nhận OTLP ở `127.0.0.1:4317/4318` và ghi sự kiện ra file JSON từng dòng.

```bash
cd code/otel && docker compose up -d
export CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_LOGS_EXPORTER=otlp OTEL_METRICS_EXPORTER=otlp
export OTEL_EXPORTER_OTLP_PROTOCOL=http/json OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
claude -p --model haiku "Use the Agent tool to start one Explore subagent that lists the files in the current folder, then reply with the count only."
cd .. && python3 -m watchtower tree otel/data/claude-code-logs.jsonl
```

Kết quả thật khi viết chương này (Claude Code 2.1.346, model Haiku 5.5):

```text
session 1a2b3c4d
  (main)  (16 events)
      a5f0c2e9b17d3e48a Explore  (6 events)
```

Cùng lần chạy đó, 5 sự kiện `api_request` (3 của session chính, 2 của subagent) có tổng `cost_usd` là **$0,0054**;
phần lớn token đầu vào là đọc cache. Đây là cách đo chi phí theo agent mà không cần đọc bản ghi
([chương 10](10-cost-control.md)).

**Cảnh báo quyền riêng tư.** Sự kiện thật chứa `user.email`, `user.account_uuid`, `organization.id` và, nếu bật các
tùy chọn chi tiết, cả nội dung prompt. Giữ collector ở `127.0.0.1`, không commit thư mục `data/` (file `.gitignore`
đã chặn sẵn), và đặt thời hạn xóa.

Test của lab ([`TreeTest`](../code/tests/test_watchtower.py)) dựng cây sâu 3 tầng (chính → planner → coder →
test-runner) với sự kiện đến **lộn thứ tự**, và cây có cha chưa từng phát sự kiện.

## Lab 6, 7, 9, 10, 11: đề bài

**Lab 6. Đưa lên mạng an toàn.** Đặt `serve` sau một identity proxy (ví dụ một proxy xác thực của nhà cung cấp cloud,
hoặc mạng riêng ảo kiểu mesh). Máy chủ chỉ nghe `127.0.0.1`; proxy lo xác thực và chuyển tiếp. Thêm file manifest để
cài như PWA trên điện thoại. Không bao giờ mở cổng thẳng ra Internet ([chương 7](07-guardrails-and-security.md)).

**Lab 7. So với đồ chính hãng.** Đặt Live Map cạnh các màn hình Anthropic có sẵn: `/usage` và trang chi phí [4],
status line [5], Remote Control [6], OpenTelemetry [3], subagent và agent view [7]. Ghi lại: cái gì hãng đã có, cái gì
chỉ bạn cần (ví dụ gộp nhiều máy, nhiều công cụ). Đó là câu hỏi "tự làm hay dùng sẵn" của [chương 18](18-agent-platform-architecture.md).

**Lab 9. Tab Admin.** Đã có lời giải mẫu: [`code/admin`](../code/admin) và [chương 15](15-case-study-admin-console.md).
Bài tập: nối cảnh báo của Lab 5 vào `/alert/<id>` của admin, và thêm một hành động mới cùng test của nó.

**Lab 10. Plugin giao diện.** Cho phép thêm tab từ một thư mục plugin; mỗi tab chạy trong `iframe` có thuộc tính
`sandbox` và chỉ nhận dữ liệu qua `postMessage`. Học cách cô lập mã của người khác ([chương 6](06-tools-and-integrations.md)).

**Lab 11. Từ táp-lô thành bàn điều phối.** Nối với nền tảng `garage` ([chương 19](19-build-a-minimal-platform.md)):
dashboard gửi yêu cầu chạy job tới bộ điều phối qua một API riêng, bộ điều phối giữ ngân sách và chính sách, và ghi sổ;
watchtower chỉ đọc sổ và log. Tách đọc và ghi thành hai dịch vụ là bài học lớn nhất của dự án.

## Nguyên tắc giữ trong lúc xây

- Dashboard quan sát; nó không chạy agent (cho tới Lab 11, và khi đó là một dịch vụ riêng).
- Mặc định chỉ đọc, chỉ nghe `127.0.0.1`; thứ gì có hành động thì có tiến trình, xác thực, nút dừng khẩn và kiểm toán
  riêng.
- Log chỉ chứa id và tên, không chứa prompt, nội dung file hay bí mật.
- Đọc bản ghi của Claude Code như một định dạng có thể đổi: phòng thủ, có test, có đường lui sang OpenTelemetry.
- Commit nhỏ; mỗi lab kết thúc bằng test.
- Dùng agent để xây nó, và theo dõi chúng trên dashboard trong lúc làm: dự án quan sát chính quá trình xây dựng nó.

## Lỗi thường gặp

- **Đếm token gấp đôi** vì cộng mọi dòng của bản ghi thay vì mỗi message một lần (Lab 2).
- **Hook làm chậm agent**: hook quan sát gọi mạng, ghi vào cơ sở dữ liệu ở xa, hoặc in ra stdout. Hãy ghi file cục bộ
  và để việc nặng cho tiến trình khác (Lab 4).
- **Hook làm chết agent**: thoát với mã khác 0 khi gặp JSON lạ. Với `PreToolUse`, mã 2 nghĩa là chặn tool [1];
  hook quan sát phải luôn thoát 0.
- **Tin cờ STUCK? tuyệt đối**: im lặng không có nghĩa là treo. Dùng nó để nhìn, không để tự động giết tiến trình.
- **Dashboard có nút "chạy"** ngay từ đầu: bề mặt tấn công lớn lên trước khi bạn hiểu hệ thống.

## Nguồn

Mở ngày 2026-12-13.

- [1] Hook của Claude Code (sự kiện, trường đầu vào, mã thoát): https://code.claude.com/docs/en/hooks
- [2] Messages API, trường `usage` và prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- [3] Giám sát bằng OpenTelemetry: https://code.claude.com/docs/en/monitoring-usage
- [4] Chi phí và `/usage`: https://code.claude.com/docs/en/costs
- [5] Status line: https://code.claude.com/docs/en/statusline
- [6] Remote Control: https://code.claude.com/docs/en/remote-control
- [7] Subagent: https://code.claude.com/docs/en/sub-agents · chạy nhiều agent song song: https://code.claude.com/docs/en/agents

## Cần viết
- Số đo một tuần dùng thật (ẩn danh): số session, tỉ lệ chờ quyền, tỉ lệ cache hit.
- Bản tiếng Anh của chương này trong `en/`.
