# 10. Kiểm soát chi phí

**Trạng thái:** Nháp · **Mục tiêu:** người đọc đo được chi phí cho mỗi việc hoàn thành, và biết đòn bẩy nào giảm chi
phí mà không giảm chất lượng.

> **Trong chiếc xe.** Tiền xăng phụ thuộc vào động cơ bạn chọn, cách bạn lái, hàng bạn chở và số xe bạn cử đi. Vé tháng
> làm các tuyến hằng ngày rẻ hơn. Thẻ xăng có hạn mức chặn một chuyến đi mất kiểm soát. Con số duy nhất quan trọng cuối
> cùng là chi phí cho mỗi đơn đã giao, không phải giá mỗi lít.

## Tiền đi đâu

- **Token** chiếm phần lớn. Mỗi lượt tính tiền toàn bộ đầu vào (ngữ cảnh) cộng đầu ra; đầu vào thường chiếm ưu thế
  (chương 1). Hướng dẫn hosting của SDK lưu ý chi phí token thường lớn hơn chi phí container ít nhất một bậc
  ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- **Hạ tầng**: container, lưu trữ, hệ thống quan sát.
- **Managed Agents** tính thêm thời gian chạy session ngoài token (beta; xem
  [bảng giá](https://platform.claude.com/docs/en/about-claude/pricing) hiện hành).

## Đo trước đã

| Ở đâu | Bạn có gì |
|---|---|
| `ResultMessage` của Agent SDK | `total_cost_usd`, `usage` (vòng lặp chính), `model_usage` (cả cây, theo model) ([cost tracking](https://code.claude.com/docs/en/agent-sdk/cost-tracking)) |
| Phản hồi Messages API | `usage.input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens` |
| Claude Code | `/usage`, status line ([costs](https://code.claude.com/docs/en/costs)) |
| OpenTelemetry | Số liệu chi phí và token, gần thời gian thực ([monitoring](https://code.claude.com/docs/en/monitoring-usage)) |
| Cấp tổ chức | Console, Usage and Cost Analytics API |

Sau đó tính **chi phí cho mỗi việc hoàn thành**: tổng chi ÷ số việc đạt tiêu chí nghiệm thu. Một lần chạy rẻ mà thất bại
rồi phải chạy lại hai lần thì không hề rẻ.

## Các đòn bẩy, theo thứ tự

Cái được miễn phí trước, cái phải đánh đổi sau:

| # | Đòn bẩy | Tác dụng | Đánh đổi |
|---|---|---|---|
| 1 | **Prompt caching** (phần đầu ổn định) | Đầu vào lặp lại chỉ tính một phần giá | Không có, nếu phần đầu ổn định (chương 5) |
| 2 | **Đọc ít hơn** | Ngữ cảnh nhỏ hơn ở mọi lượt sau: `grep` trước khi `read`, `head`/`tail` cho log | Agent có thể bỏ sót; hãy cho nó cách đọc thêm |
| 3 | **Ít công cụ hơn, tốt hơn** | Phần đầu cố định nhỏ hơn, ít lần gọi phí phạm | Công sức thiết kế công cụ (chương 6) |
| 4 | **Giới hạn**: `max_turns`, `max_budget_usd`, ngân sách theo việc | Chặn những lần chạy mất kiểm soát | Lần chạy bị chặn sẽ dở dang: phải xử lý |
| 5 | **Effort** (`low` … `max`) | Effort thấp = ít bước suy luận hơn, ngắn hơn | Chất lượng ở việc khó |
| 6 | **Model theo vai trò** | Model nhỏ hơn cho worker chủ yếu đọc | Chất lượng; và cache tính riêng theo model |
| 7 | **Giao việc đọc** cho subagent | Ngữ cảnh của agent cha giữ nhỏ | Mỗi subagent trả tiền phần đầu riêng (chương 4) |
| 8 | **Gom lô** việc không gấp (Message Batches API) | Giá thấp hơn, kết quả có sau | Không tương tác được |

Hai lưu ý từ hướng dẫn chính thức: hãy thử model mạnh hơn với **effort thấp hơn** trước khi dựng một chuỗi nhiều
model, vì một model thì giữ một cache; và chỉnh effort **theo từng tuyến việc**, đo trên việc thật, thay vì chỉnh chung.

## Ví dụ trước/sau, đo thật

Việc: "liệt kê các test hỏng trong log CI". Log giả lập 900 dòng (≈ 88 KB) có 3 test hỏng. Hai cách hỏi:

- **Trước**: agent tự đọc cả `ci.log`.
- **Sau**: đưa cho agent đoạn trích chỉ gồm dòng `FAILED` và stack trace (≈ 1 KB). Đoạn trích được cắt bằng code, không
  bằng model: `grep` không tốn token.

Chạy bằng [`code/examples/cost_ab.py`](https://github.com/phamtuanchip/agent_book/tree/main/code/examples/cost_ab.py)
(Claude Code CLI, model `haiku`, chỉ có công cụ `Read`), ba lần mỗi cách, ngày 2026-12-13:

| Lần | Cách | Lượt | Token đầu vào (gồm cache) | Token đầu ra | Chi phí | Tìm đủ lỗi |
|---|---|---|---|---|---|---|
| 1 | Trước | 5 | 115.859 | 777 | $0,0117 | 3/3 |
| 1 | Sau | 2 | 11.522 | 274 | $0,0008 | 3/3 |
| 2 | Trước | 4 | 87.562 | 755 | $0,0064 | 3/3 |
| 2 | Sau | 2 | 11.681 | 450 | $0,0008 | 3/3 |
| 3 | Trước | 4 | 87.581 | 723 | $0,0064 | 3/3 |
| 3 | Sau | 2 | 11.522 | 299 | $0,0003 | 3/3 |

Đọc bảng:

- Token đầu vào giảm khoảng **8 lần**, chi phí giảm **8 đến 20 lần**; chất lượng (tìm đủ 3 lỗi) không đổi.
- Khoảng 11.000 token của cách "sau" gần như toàn là phần cố định: system prompt và định nghĩa công cụ. Đó là "trọng
  lượng xe" mà mọi chuyến đều phải chở; muốn giảm tiếp thì phải bớt công cụ, không phải bớt dữ liệu.
- Lần 1 "trước" tốn gấp đôi lần 2 và 3 vì model đọc file theo nhiều lượt hơn: **cùng một việc, chi phí dao động**. Một
  lần đo không đủ; hãy chạy vài lần và nhìn khoảng.
- Phép đo này nhỏ (một loại log, một model, ba lần). Nó chứng minh cách đo, không chứng minh con số cho hệ thống của
  bạn. Hãy chạy lại với log thật của bạn.

Phần tiết kiệm đến từ việc **đọc ít hơn**, không phải từ model rẻ hơn. Hãy luôn đo chất lượng cạnh chi phí (chương
12), nếu không bạn sẽ "tiết kiệm" bằng cách làm ra sản phẩm tệ hơn.

## Ô "chi phí mỗi việc" trên dashboard

Con số đáng nhìn mỗi sáng không phải "tổng tiền tháng này" mà là **chi phí mỗi việc, theo loại agent, theo ngày**: nó
cho biết một loại việc bỗng đắt lên (prompt mới làm vỡ cache, model đổi, agent đọc nhiều hơn). Trong `garage`, mỗi job
đã có một dòng trong bảng `spend`, nên ô này chỉ là một câu SQL (`Ledger.cost_report`):

```sql
SELECT date(j.created, 'unixepoch') AS day, j.agent, COUNT(*),
       SUM(j.status NOT IN ('succeeded', 'needs_approval', 'merged')),   -- số job hỏng
       COALESCE(SUM(s.cost_usd), 0), COALESCE(AVG(s.cost_usd), 0)
FROM jobs j LEFT JOIN spend s ON s.job_id = j.id
WHERE j.status NOT IN ('queued', 'running')
GROUP BY day, j.agent ORDER BY day, j.agent;
```

```console
$ python -m garage report --db nightly.sqlite3
day        agent      jobs failed   total $   mean $
2026-12-13 fixer         1      0    0.0422   0.0422
```

(Đó là job hằng đêm chạy thật ở chương 13.) Hai chi tiết thiết kế:

- Job hỏng vẫn được đếm, kể cả khi không có dòng chi phí: một việc thất bại mà rẻ vẫn là thất bại, và "chi phí mỗi việc
  thành công" mới là con số thật (tổng tiền chia cho số việc xong).
- Job đang chạy không được đếm, để ô không nhảy lên xuống giữa chừng.

Nếu bạn dùng OpenTelemetry (chương 9) thay vì sổ của nền tảng, cùng ô này lấy từ sự kiện `api_request` (có `cost_usd`),
gom theo `session.id` rồi theo loại agent.

## Ngân sách trên một nền tảng

Một nền tảng cần ngân sách ở ba cấp:

| Cấp | Cơ chế | Trong [`code/garage`](https://github.com/phamtuanchip/agent_book/tree/main/code/garage) |
|---|---|---|
| Mỗi lần chạy | `max_budget_usd`, `max_turns` từ đặc tả agent | `AgentSpec.max_budget_usd` → tùy chọn SDK |
| Mỗi tenant | Từ chối job mới nếu trường hợp xấu nhất vượt phần còn lại | `Dispatcher.submit` ném `BudgetExceeded` |
| Toàn cục | Giới hạn chạy đồng thời, rate limit, trần theo ngày | `Dispatcher(max_concurrency=…)` |

Việc kiểm tra ngân sách của SDK diễn ra sau mỗi phản hồi của model, nên chi tiêu có thể vượt trần tối đa một phản hồi
(cộng các subagent đang chạy): hãy chừa khoảng dư ([agent loop](https://code.claude.com/docs/en/agent-sdk/agent-loop)).

## Chi phí của giao việc và fork

- Mỗi subagent trả tiền cho system prompt, định nghĩa công cụ và những gì nó đọc. Mười worker cùng đọc một file 20.000
  token thì tốn gấp mười lần file đó.
- Một fork gửi lại toàn bộ lịch sử của agent cha ở mỗi lượt của nó (chương 3).
- Tỏa ra quá rộng còn chạm rate limit; hãy chia lô.

## Lỗi thường gặp

- **Tối ưu giá mỗi token thay vì chi phí mỗi việc.**
- **Không có trần** cho agent chạy không người trông.
- **Thứ làm vỡ cache** âm thầm nhân hóa đơn lên (dấu thời gian trong system prompt).
- **Đổi ba đòn bẩy cùng lúc**, nên không biết cái nào giúp, cái nào hại.

## Cần viết
- Cùng phép đo trước/sau với một model lớn hơn và log thật (có thông tin nhạy cảm đã được che).
- Cảnh báo khi chi phí trung bình mỗi việc của một agent tăng quá 2 lần so với tuần trước.
