# 9. Quan sát và dashboard

**Trạng thái:** Nháp · **Mục tiêu:** người đọc biết Claude cho sẵn những gì để quan sát, cần ghi lại những gì, và khi
nào nên tự xây màn hình theo dõi.

> **Trong chiếc xe.** Bảng đồng hồ (táp-lô) cho thấy tốc độ, xăng và đèn cảnh báo của một chiếc xe; camera hành trình
> ghi lại chuyến đi; người vận hành đội xe thêm định vị GPS để thấy mọi xe trên một bản đồ. Không thứ nào trong số đó
> lái xe. Dashboard của agent cũng vậy: nó **đọc** những gì agent làm, không bao giờ hành động thay agent.

## Ba loại tín hiệu

| Tín hiệu | Câu hỏi | Nguồn từ agent | Trong chiếc xe |
|---|---|---|---|
| **Trạng thái** | Cái gì đang chạy, và nó có cần tôi không? | Hook, dòng message của SDK, Agent view | Đèn cảnh báo, "cửa đang mở" |
| **Sự kiện và vết (trace)** | Chuyện gì đã xảy ra, theo thứ tự nào, agent nào làm? | Hook, event và trace OpenTelemetry, bản ghi | Camera hành trình và sổ lộ trình |
| **Số liệu (metric)** | Bao nhiêu, bao lâu một lần, mất bao lâu? | Metric OpenTelemetry, `ResultMessage.total_cost_usd`, các API phân tích | Đồng hồ xăng, đồng hồ công-tơ-mét |

## OpenTelemetry có phải là táp-lô hay bộ điều phối không?

Không phải cả hai. Ba thứ này hay bị nhầm:

| Thứ | Vai trò | Trong chiếc xe |
|---|---|---|
| **OpenTelemetry (OTel)** | Một **chuẩn mở** để phát và chuyển số liệu, sự kiện, vết từ chương trình tới bất kỳ hệ thống lưu trữ nào. Nó không có màn hình, không ra quyết định | **Cổng chẩn đoán OBD-II và bó dây tín hiệu**: mọi xe xuất dữ liệu theo một chuẩn, máy đọc nào cũng cắm vào được |
| **Dashboard** (Grafana, Datadog, màn hình tự làm ở chương 16) | **Hiển thị** những gì OTel và hook gửi về; chỉ đọc | **Táp-lô** và màn hình theo dõi đội xe |
| **Bộ điều phối AI** (orchestrator, dispatcher ở chương 4, 18, 19) | **Ra quyết định**: giao job, chạy, dừng, thử lại, áp hạn mức | **Người điều phối đội xe** |

Một nền tảng tốt dùng cả ba, tách bạch: bộ điều phối chạy agent; agent và bộ điều phối phát tín hiệu qua OTel (và hook);
dashboard đọc tín hiệu đó. Vì OTel là chuẩn, đổi hãng agent hay đổi công cụ dashboard đều không phải đi dây lại.

## Anthropic cung cấp gì (theo tài liệu, 2026-12-12)

| Lựa chọn | Trạng thái trực tiếp mỗi session | Trạng thái từng subagent | Token/chi phí |
|---|---|---|---|
| Agent view `claude agents` (research preview, terminal; có `--json`) | Có: Working / Needs input / Idle / Completed / Failed | Không (danh sách phẳng) | Qua `/usage` |
| Status line, `/usage` | Session hiện tại | Không | Session hiện tại + cục bộ 24h/7 ngày |
| Remote Control, Claude Code on the web (điện thoại/web) | Có, theo session | Tiến độ subagent được đồng bộ | Theo gói |
| Xuất OpenTelemetry ([monitoring](https://code.claude.com/docs/en/monitoring-usage)) | Không (bộ đếm + sự kiện) | Dựng lại được: sự kiện mang `agent_id`, `parent_agent_id` | Có, gần thời gian thực |
| Phân tích cho Team/Enterprise, Console, Analytics API | Không | Không (API beta nhóm theo agent/session) | Tổng hợp, có độ trễ |
| Trình xem session của Managed Agents ([session observability](https://platform.claude.com/docs/en/managed-agents/session-observability)) | Có | Có (theo luồng) | Có |
| Agent SDK ([observability](https://code.claude.com/docs/en/agent-sdk/observability)) | Nếu bạn tự xây | Qua hook/message | Có |

Chưa có dashboard chính thức nào hiển thị trực tiếp cây session → subagent của nhiều session, nhiều máy trên web và
điện thoại. Một nền tảng chạy agent cho nhiều người dùng cần táp-lô của riêng nó (chương 18-19).

## OpenTelemetry cho agent chạy bằng SDK

SDK thừa hưởng cấu hình OpenTelemetry từ biến môi trường. Theo
[hướng dẫn hosting](https://code.claude.com/docs/en/agent-sdk/hosting) (trace cần cờ beta enhanced-telemetry):

```bash
CLAUDE_CODE_ENABLE_TELEMETRY=1
CLAUDE_CODE_ENHANCED_TELEMETRY_BETA=1      # chỉ cần cho trace
OTEL_TRACES_EXPORTER=otlp
OTEL_METRICS_EXPORTER=otlp
OTEL_LOGS_EXPORTER=otlp
OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
OTEL_EXPORTER_OTLP_ENDPOINT=http://collector.example.com:4318
```

Nội dung prompt và tham số công cụ **không** được xuất theo mặc định; có cờ để bật, và bạn nên cân nhắc kỹ trước khi
dùng. Gửi dữ liệu tới bất kỳ OpenTelemetry collector nào; vì OTel là chuẩn mở, cùng đường ống đó nhận được dữ liệu từ
agent của hãng khác (chương 17).

## Thử ngay: một collector cục bộ trong 5 phút

Thư mục [`code/otel`](../code/otel) có một OpenTelemetry Collector chạy bằng Docker Compose, chỉ nghe ở `127.0.0.1`,
ghi sự kiện và metric của Claude Code ra file JSON từng dòng:

```bash
cd code/otel && docker compose up -d
export CLAUDE_CODE_ENABLE_TELEMETRY=1 OTEL_LOGS_EXPORTER=otlp OTEL_METRICS_EXPORTER=otlp
export OTEL_EXPORTER_OTLP_PROTOCOL=http/json OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
claude            # làm việc như thường; sự kiện chảy vào code/otel/data/
```

Cấu hình này đã được chạy thật khi viết sách (Collector contrib 0.167.0, Claude Code 2.1.346). Một phiên nhỏ với
một subagent sinh ra các sự kiện `user_prompt`, `api_request`, `tool_decision`, `tool_result`,
`assistant_response`, `subagent_completed`; mỗi `api_request` có `model`, token theo loại, `cost_usd`, và với subagent
thì có `agent_id`. Lệnh `python3 -m watchtower tree` ([chương 16](16-practice-project-ai-orchestration.md), Lab 8)
vẽ cây agent từ file đó. Muốn có biểu đồ, thêm một backend (Prometheus cho metric, một kho log cho sự kiện) vào
`collector.yaml`; file JSON là đủ để học.

Sự kiện thật mang `user.email`, id tài khoản, id tổ chức; bật tùy chọn chi tiết thì có cả prompt. Coi file telemetry
như dữ liệu cá nhân: chỉ lưu cục bộ, không commit, có hạn xóa.

## Ghi lại gì cho mỗi lần chạy agent

Một schema sự kiện tối thiểu dùng được cho cả một laptop lẫn một nền tảng:

| Trường | Ví dụ | Vì sao |
|---|---|---|
| `ts` | `1765540000.123` | Sắp thứ tự |
| `tenant`, `job_id` | `acme`, `9f2c…` | Ai và chuyến nào (nền tảng) |
| `session_id` | từ SDK | Tiếp tục, liên kết tới bản ghi |
| `agent_id`, `parent_agent_id`, `agent_type` | `a7…`, `a1…`, `reviewer` | Dựng lại cây |
| `kind` | `job.started`, `tool.called`, `tool.blocked`, `job.finished` | Chuyện gì đã xảy ra |
| `tool` | `Bash` | Bộ điều khiển nào đã được dùng |
| `cost_usd`, `turns`, `result` | `0.42`, `11`, `success` | Xăng và kết quả |

Mặc định hãy ghi **ID và tên, không ghi nội dung**. Nội dung (prompt, văn bản file, output lệnh) thuộc về bản ghi, với
quyền truy cập chặt hơn. [`code/garage/ledger.py`](../code/garage/ledger.py) lưu đúng loại sự kiện này trong SQLite.

Trong dòng message của SDK bạn có sẵn phần lớn những thứ này: system message `init` mang thông tin session; message từ
bên trong subagent mang `parent_tool_use_id`; `ResultMessage` mang `total_cost_usd`, `usage`, `model_usage` (cả cây),
`num_turns` và `session_id` ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

## Tự xây màn hình theo dõi (táp-lô)

- Nó **không phải harness**: nó đọc hook, sự kiện trong luồng và bản ghi. Không gọi model, không tốn token, chỉ đọc.
- Kiến trúc đơn giản: hook quan sát hoặc luồng SDK → log sự kiện (JSONL hoặc SQLite) → bộ chiếu (trạng thái hiện tại
  của mỗi session/agent) → cây trực tiếp, lịch sử, cảnh báo → phục vụ phía sau identity proxy.
- Lỗ hổng hay gặp: subagent lồng nhau bị hiển thị phẳng. Sửa bằng `parent_agent_id` từ sự kiện OpenTelemetry, bằng
  `parent_tool_use_id` từ luồng SDK, hoặc bằng `claude agents --json`.
- Chỉ xây nó trên Agent SDK khi nó còn phải **khởi động và điều khiển** agent: khi đó hãy thêm một dịch vụ chạy agent
  riêng với guardrail riêng (chương 19), và giữ dashboard làm giao diện của dịch vụ đó.

## Cảnh báo: cái gì đáng được thông báo

Đèn cảnh báo lúc nào cũng sáng sẽ bị phớt lờ. Hãy cảnh báo những trạng thái cần con người, hoặc liên quan tới tiền:

| Cảnh báo | Luật | Trong chiếc xe |
|---|---|---|
| Cần đầu vào | Session chờ duyệt lâu hơn N phút | Chuông "cửa đang mở" |
| Bị kẹt | Đang chạy, nhưng không có sự kiện mới (hoặc không có commit) trong N phút | Xe nổ máy không trong bãi đỗ |
| Vượt ngân sách | Chi tiêu của một job hoặc tenant vượt 80% hạn mức | Đèn báo hết xăng |
| Lỗi tăng vọt | Job thất bại trên X% trong giờ qua | Nhiều xe hỏng cùng lúc |
| Chạm chính sách | Sự kiện `tool.blocked`, nhất là khi lặp lại | Có người cứ thử mở cánh cửa đã khóa |
| Lỗi kho lưu | Message `mirror_error` của SDK khi không lưu được bản ghi | Camera hành trình ngừng ghi |

**Đừng** cảnh báo cho mỗi job hoàn thành; hãy gom chúng vào bản tóm tắt hằng ngày.

## Lỗi thường gặp

- **Ghi nội dung theo mặc định**, rồi phát hiện log chứa khóa bí mật và dữ liệu khách hàng.
- **Màn hình theo dõi có thể hành động**: chỉ cách một lỗi nữa là chạy lệnh. Hãy giữ nó chỉ đọc.
- **Không có cây**: bốn mươi agent trong một danh sách phẳng không cho bạn biết ai khởi động ai.
- **Chỉ biết chi phí từ hóa đơn cuối tháng**: hãy ghi chi phí cho mỗi job từ result message.

## Cần viết
- Thêm Prometheus và một dashboard dựng sẵn vào `code/otel`, kèm ảnh chụp.
