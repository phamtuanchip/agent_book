# 11. Độ tin cậy và phục hồi

**Trạng thái:** Nháp · **Mục tiêu:** công việc của agent sống sót qua treo, sập và những lượt chạy tệ.

> **Trong chiếc xe.** Xe thì có lúc hỏng. Một đội xe chuyên nghiệp lên kế hoạch cho chuyện đó: bảo dưỡng định kỳ, lốp
> dự phòng, cứu hộ, tài xế gọi về ở mỗi điểm dừng, và hàng được giao ngay khi tới nơi thay vì dồn hết đến cuối ngày.
> Nếu xe tải hỏng lúc bốn giờ chiều, các đơn buổi sáng đã an toàn.

## Những gì có thể hỏng

| Sự cố | Ví dụ | Nguyên nhân thường gặp |
|---|---|---|
| Treo | Agent ngừng phát sự kiện | Chờ một lần duyệt không ai thấy; lệnh bị treo; mất kết nối |
| Sập | Tiến trình hoặc container chết | Hết bộ nhớ, node khởi động lại, deploy |
| Vòng lặp | Agent lặp lại cùng một bước thất bại | Bản giao việc tệ, lỗi công cụ mà nó không đọc hiểu được |
| Chạm giới hạn | `error_max_turns`, `error_max_budget_usd` | Việc lớn hơn ngân sách |
| Lỗi API | Rate limit (429), quá tải, timeout | Tải cao, tỏa ra quá rộng |
| Kết quả sai | Test qua nhưng hành vi sai | Kiểm tra nghiệm thu yếu |
| Mất việc | Làm xong, nhưng không bao giờ được lưu | Chỉ lưu ở cuối |

## Lưu sớm, lưu thường xuyên

Một sự cố thật: một agent từ xa được giao việc đã chạy qua test, chưa push, bị treo, và toàn bộ kết quả mất khi sandbox
của nó bị thu hồi. Lần chạy lại bắt buộc push từng bước nhỏ và đã hoàn thành.

Quy tắc:

- Agent được giao việc **commit và push theo từng bước nhỏ**, hoặc tải artifact lên dần trong lúc làm.
- Git (hoặc object storage) là nguồn sự thật, không phải trí nhớ của agent hay đĩa sandbox của nó.
- Ghi luật vào bản giao việc **và** kiểm tra từ bên ngoài (màn hình theo dõi cảnh báo khi "đang chạy, không có commit
  mới").

## Session và tiếp tục

Agent SDK giữ bản ghi của session và cho phép **tiếp tục** (resume) theo `session_id` hoặc **rẽ nhánh** (fork) một
session ([sessions](https://code.claude.com/docs/en/agent-sdk/sessions)). Mặc định bản ghi nằm trên đĩa cục bộ của
tiến trình; chúng không sống sót qua việc khởi động lại container. Để tiếp tục trên máy khác, hãy cấu hình một bộ chuyển
đổi **`SessionStore`** sao chép bản ghi về backend của riêng bạn
([session storage](https://code.claude.com/docs/en/agent-sdk/session-storage)). File làm việc và file memory cần chỗ
lưu riêng (volume, đồng bộ object store).

```python
options = ClaudeAgentOptions(resume=session_id, session_store=my_store)   # chạy tiếp trên máy bất kỳ
```

Nền tảng mẫu có một `SessionStore` trên SQLite: [`code/garage/session_store.py`](../code/garage/session_store.py).
Nó cài đặt hai phương thức bắt buộc (`append`, `load`) và bốn phương thức tùy chọn (`list_sessions`,
`list_session_summaries`, `delete` có xóa dây chuyền, `list_subkeys` cho bản ghi của subagent), và **qua bộ test tương
thích (conformance suite) do chính Agent SDK cung cấp** (`claude_agent_sdk.testing.run_session_store_conformance`,
[`code/tests/test_session_store.py`](../code/tests/test_session_store.py)). Để chắc bộ test thật sự kiểm tra, một bản
cố tình hỏng (trả bản ghi theo thứ tự ngược) đã được chạy thử và bị bộ test bắt lỗi. Đổi SQLite sang cơ sở dữ liệu bạn
đang dùng thì giữ nguyên hình dạng: bản ghi theo thứ tự, khóa theo dự án, session và subpath, và một dòng tóm tắt được
cập nhật khi `append`.

**Chạy thật: tiếp tục trên "máy khác"** (2026-12-13,
[`code/examples/resume_elsewhere.py`](../code/examples/resume_elsewhere.py)). Hai lần chạy dùng hai thư mục cấu hình
khác nhau (`CLAUDE_CONFIG_DIR`), nên lần thứ hai **không có bản ghi nào trên đĩa của nó**; thứ duy nhất hai lần chung là
file SQLite của kho:

```console
$ python examples/resume_elsewhere.py /tmp/hostA s.db /tmp/work "Remember the code word maple-42. Reply OK."
session 41c3c6a1-…  cost $0.0003  answer 'OK'
$ python examples/resume_elsewhere.py /tmp/hostB s.db /tmp/work "What was the code word?" 41c3c6a1-…
session 41c3c6a1-…  cost $0.0005  answer 'The code word was **maple-42**.'
```

Đối chứng: cùng lệnh thứ hai trên một thư mục cấu hình mới **không** có `session_store` thất bại với `No conversation
found with session ID`. Ví von: sổ bảo dưỡng nằm ở văn phòng hãng chứ không nằm trong hộc xe, nên xưởng nào cũng đọc
được lịch sử của chiếc xe. Lưu ý: thư mục làm việc phải cùng đường dẫn ở cả hai máy, vì khóa dự án trong kho được suy
ra từ nó.

Hãy để ý các system message `mirror_error`: khi không ghi được một lô vào kho, SDK bỏ lô đó và chạy tiếp.

Khi một lần chạy kết thúc vì chạm giới hạn (`error_max_turns`), kết quả vẫn mang `session_id`: hãy tiếp tục với giới
hạn cao hơn thay vì bắt đầu lại.

## Timeout, thử lại và tính lũy đẳng

- SDK của Anthropic đã tự thử lại các lỗi API tạm thời (mặc định 2 lần); đừng bọc thêm vòng thử lại của riêng bạn.
- Cả một **job** agent lại là chuyện khác: chỉ thử lại nếu nó **lũy đẳng** (idempotent: chạy hai lần không gây hại),
  hoặc nếu nó tiếp tục từ tiến độ đã lưu của chính nó.
- SDK không có timeout cấp session: hãy giới hạn lần chạy bằng `max_turns` và timeout theo đồng hồ trong bộ điều phối
  của bạn ([hosting: known limitations](https://code.claude.com/docs/en/agent-sdk/hosting)).
- Thử lại: số lần có giới hạn, chờ tăng dần theo hàm mũ có nhiễu ngẫu nhiên, và một trạng thái "dead-letter" mà bạn có
  xem.

Trong [`code/garage/dispatcher.py`](../code/garage/dispatcher.py), runner bị sập sẽ đánh dấu job `failed` và ghi lại
lỗi; bản thân bộ điều phối vẫn chạy tiếp. Đó là mức tối thiểu. Chỉ thêm thử lại tự động cho các agent bạn đã đánh dấu
là lũy đẳng.

Trong nền tảng mẫu, timeout theo đồng hồ treo tường là một tham số của bộ điều phối: `Dispatcher(job_timeout_s=...)`
bọc lần chạy trong `asyncio.wait_for`; hết giờ thì job thành `timed_out` và sổ cái có `job.timeout`
([chương 19](19-build-a-minimal-platform.md), bài tập 2, có test).

## Phát hiện agent bị kẹt

Màn hình theo dõi (chương 9) thấy được sự cố treo mà chính agent không thấy:

- **Đang chạy, không có sự kiện trong N phút** → có lẽ bị treo.
- **Đang chạy, không có commit hay artifact trong N phút** với job viết code → có lẽ đang lặp.
- **Đang chờ đầu vào** → cần một người xem.

Cách xử lý: dừng nó, đọc bản ghi, khởi động lại **với bản giao việc tốt hơn**, không phải với bản cũ.

## Checkpoint và tua lại

Claude Code có thể tua thay đổi file về một checkpoint trước đó; SDK có `enable_file_checkpointing`. Nhánh git làm điều
tương tự cho mọi thứ đã commit. Hãy ưu tiên git: nó được chia sẻ, được review và sống sót khi máy hỏng.

## Thay đổi model và SDK

- Model được ngừng hỗ trợ theo lịch công bố; hãy ghim ID model trong đặc tả agent và lên kế hoạch chuyển đổi
  ([models overview](https://platform.claude.com/docs/en/about-claude/models/overview)).
- Agent SDK đóng gói kèm một binary Claude Code ghim theo phiên bản SDK: nhận bản vá, đọc changelog trước khi lên bản
  minor ([hosting](https://code.claude.com/docs/en/agent-sdk/hosting)).
- Chạy lại evals (chương 12) trước khi đổi bất kỳ cái nào. Trong chiếc xe: đời xe mới cần đăng kiểm mới.

## Checklist cho việc giao đi chạy lâu

```text
[ ] Bản giao việc ghi: commit và push (hoặc tải lên) sau mỗi bước hoàn thành
[ ] Đã đặt max_turns và max_budget_usd; bộ điều phối có timeout theo đồng hồ
[ ] Bản ghi session được sao chép ra kho bền vững (SessionStore)
[ ] Thư mục làm việc nằm trên volume, hoặc việc được push trước khi container kết thúc
[ ] Màn hình theo dõi cảnh báo: cần đầu vào, không có sự kiện trong N phút, không có commit trong N phút
[ ] Khi chạm giới hạn, job tiếp tục được từ session_id của nó
[ ] Job lũy đẳng, hoặc không được tự động thử lại
[ ] Báo cáo cuối liệt kê những gì đã lưu và lưu ở đâu
```

## Lỗi thường gặp

- **Tin vào đĩa sandbox.**
- **Thử lại một job không lũy đẳng** (nó gửi e-mail hai lần).
- **Khởi động lại với chính bản giao việc** đã gây ra vòng lặp.
- **Không ghim model**, để nó thay đổi dưới chân một agent đang chạy tốt.

## Cần viết
- Tiếp tục session khi worker chết **giữa** một lượt (không phải giữa hai lượt), và đo lô nào bị mất.
